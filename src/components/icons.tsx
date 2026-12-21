import { ReactNode } from 'react';

// Icone SVG con tratti netti (linecap "square", linejoin "miter") per lo stile spigoloso.
interface IconProps {
  className?: string;
}

interface SvgIconProps extends IconProps {
  children: ReactNode;
}

const SvgIcon = ({ className, children }: SvgIconProps) => (
  <svg
    className={className}
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth={2}
    strokeLinecap="square"
    strokeLinejoin="miter"
    aria-hidden="true"
  >
    {children}
  </svg>
);

export const PanelIcon = ({ className = 'h-5 w-5' }: IconProps) => (
  <SvgIcon className={className}>
    <rect x="3" y="4" width="18" height="16" />
    <path d="M9 4v16" />
  </SvgIcon>
);

export const FileIcon = ({ className = 'h-4 w-4' }: IconProps) => (
  <SvgIcon className={className}>
    <path d="M6 3h9l4 4v14H6z" />
    <path d="M14 3v5h5" />
  </SvgIcon>
);

export const UploadIcon = ({ className = 'h-5 w-5' }: IconProps) => (
  <SvgIcon className={className}>
    <path d="M12 16V4M7 9l5-5 5 5" />
    <path d="M4 15v5h16v-5" />
  </SvgIcon>
);

export const ArrowIcon = ({ className = 'h-5 w-5' }: IconProps) => (
  <SvgIcon className={className}>
    <path d="M5 12h14M13 6l6 6-6 6" />
  </SvgIcon>
);
