from typing import Final
import re

CHUNK_DIM: Final = 400;                                             # parole target per chunk
OVERLAP: Final = 0.2;                                               # frazione di overlap
MIN_CHUNK_WORDS: Final = 15                                         # sotto questa soglia il chunk viene fuso con il vicino
EMBED_OUTPUT_DIM: Final = 1024                                      # dimensione del vettore di output
NAMESPACE_FILE_NAME: Final = 'e266362c-c55e-48b7-b1ae-40678f947eb3' # namespace generato per creare degli uuid univoci sui nomi del file
UUID_STR_SIZE: Final = 36                                           # length of UUID
IMAGES_DIR: Final = "data/images"
IMG_REGEX = re.compile(r"\[\[img:([^\]]+)\]\]")                           # img regex