interface LogoProps {
  className?: string;
}

const Logo = ({ className = '' }: LogoProps) => (
  <h1 className={`pixel-shadow select-none font-pixel text-2xl font-bold tracking-wider text-primary ${className}`}>
    RagiPy
  </h1>
);

export default Logo;
