import json
import unicodedata
from dataclasses import asdict
from pathlib import Path
from pypdf import PdfReader, PageObject
from schemas.types import Chunk
import re

from constants import CHUNK_DIM, MIN_CHUNK_WORDS, OVERLAP, IMAGES_DIR

import pymupdf

from typing import Final

# le tue funzioni già portate in Python:
# splitSentences, retrieveChunks, CHUNK_DIM, OVERLAP


# MIN_CHUNK_WORDS, CHUNK_DIM e OVERLAP: le tue costanti, come nel TS

_SENTENCE_BOUNDARY = re.compile(r'(?<=[.!?])\s+(?=["\'(\[]?[A-Z0-9])')
_ABBREVIATIONS = {
    "e.g.", "i.e.", "etc.", "fig.", "figs.", "eq.", "eqs.", "vs.", "cf.",
    "dr.", "mr.", "mrs.", "ms.", "prof.", "no.", "sec.", "approx.",
}

def countWords(s: str) -> int:
    return len(s.split())

def splitSentences(text: str) -> list[str]:
    """Split in frasi con una regex: non spezza sulle abbreviazioni note,
    sulle iniziali ("J. Smith") né sui decimali ("3.14")."""
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    sentences: list[str] = []
    for part in _SENTENCE_BOUNDARY.split(normalized):
        part = part.strip()
        if not part:
            continue
        if sentences:
            lastWord = sentences[-1].split(" ")[-1]
            if lastWord.lower() in _ABBREVIATIONS or re.fullmatch(r"[A-Z]\.", lastWord):
                sentences[-1] += " " + part
                continue
        sentences.append(part)
    return sentences

def splitLongSentence(sentence: str, maxWords: int) -> list[str]:
    """Se una "frase" supera il budget (pseudocodice, tabelle, elenchi)
    la spezzo a parole in pezzi da massimo maxWords."""
    words = sentence.split()
    if len(words) <= maxWords:
        return [sentence]
    return [
        " ".join(words[i : i + maxWords])
        for i in range(0, len(words), maxWords)
    ]

def extractFigures(filePath: Path, outDir: Path) -> dict[int, list[Path]]:
    outDir.mkdir(parents=True, exist_ok=True)
    figures: dict[int, list[Path]] = {}

    with pymupdf.open(filePath) as doc:
        for pageNumber, page in enumerate(doc, start=1):
            for i, rect in enumerate(page.cluster_drawings()):
                if rect.width < 80 or rect.height < 80:
                    continue
                # margine per non tagliare le etichette sul bordo
                clip = (rect + (-10, -10, 10, 10)) & page.rect
                path = outDir / f"img-p{pageNumber}-{i}.png"
                page.get_pixmap(clip=clip, dpi=150).save(path)
                figures.setdefault(pageNumber, []).append(path)

    return figures

def retrieveChunks(
    text: str,
    maxWords: int,
    page: int,
    filePath: Path,
    pageImages: dict[int, list[Path]],
    context: str | None = None,
    overlap: float = 0.1,
) -> list[Chunk]:
    sentences = [
        piece
        for s in splitSentences(text)
        for piece in splitLongSentence(s, maxWords)
    ]
    overlapWords = int(maxWords * overlap)

    chunks: list[list[str]] = []  # ogni chunk è una lista di frasi
    current: list[str] = []
    currentWords = 0

    for sentence in sentences:
        w = countWords(sentence)

        if currentWords + w > maxWords and current:
            chunks.append(current)

            # overlap: riparto dalle ultime frasi che stanno nel budget di overlap
            carry: list[str] = []
            carryWords = 0
            for prev in reversed(current):
                cw = countWords(prev)
                if carryWords + cw > overlapWords:
                    break
                carry.insert(0, prev)
                carryWords += cw
            current = carry
            currentWords = carryWords

        current.append(sentence)
        currentWords += w
    if current:
        chunks.append(current)

    # Fondo i chunk troppo piccoli (es. ultimo chunk di una pagina) col precedente
    merged: list[list[str]] = []
    for c in chunks:
        size = countWords(" ".join(c))
        if size < MIN_CHUNK_WORDS and merged:
            merged[-1].extend(c)
        else:
            merged.append(c)

    links = [f"[[img:{path.name}]]" for path in pageImages.get(page, [])]

    # pagina con figure ma senza testo: serve comunque un chunk
    if links and not merged:
        merged.append([])

    result = [
        Chunk(
            text=" ".join(c),
            page=page,
            context=context or "",
            id=f"{page}-{index}",
            docId=filePath.stem
        )
        for index, c in enumerate(merged)
    ]

    if links:
        result[-1].text = " ".join([result[-1].text, *links]).strip()

    return result

def readPdf(filePath: Path) -> list[list[Chunk]]:
    reader = PdfReader(filePath)

    # NFKC risolve le ligature: ﬁ -> fi
    pages: list[str] = [
        unicodedata.normalize("NFKC", page.extract_text() or "")
        for page in reader.pages
    ]
    if not pages:
        return []

    outDir = Path(IMAGES_DIR).absolute()
    pageImages: dict[int, list[Path]] = extractFigures(filePath, outDir)
    sentences = splitSentences(pages[0])
    context = sentences[0] if sentences else ""  # prima frase della prima pagina

    return [
        retrieveChunks(text, CHUNK_DIM, pageNumber, filePath, pageImages, context, OVERLAP)
        for pageNumber, text in enumerate(pages, start=1)
    ]


def convertChunksToJson(filePath: str | Path, chunksPerPage: list[list[Chunk]]) -> None:
    result = [asdict(chunk) for page in chunksPerPage for chunk in page]
    Path(filePath).write_text(
        json.dumps(result, ensure_ascii=False), encoding="utf-8"
    )


def convertFileInDir(filePathPdf: Path, dirPathJson: str | Path) -> Path:
    """Converte un singolo PDF in JSON e restituisce il path del file creato."""
    filePathPdf = Path(filePathPdf)
    dirPathJson = Path(dirPathJson)

    if not Path.exists(dirPathJson):
        dirPathJson.mkdir(parents=True, exist_ok=True)

    fileJson = dirPathJson / filePathPdf.with_suffix(".json").name
    convertChunksToJson(fileJson, readPdf(filePathPdf))
    return fileJson


def convertAllFilesInDir(dirPathPaper: Path, dirPathJson: str | Path) -> None:
    for filePath in sorted(Path(dirPathPaper).iterdir()):
        if not filePath.is_file() or filePath.suffix.lower() != ".pdf":
            continue
        try:
            convertFileInDir(filePath, dirPathJson)
        except Exception as err:
            print(f"Errore su {filePath.name}: {type(err).__name__}: {err}")
