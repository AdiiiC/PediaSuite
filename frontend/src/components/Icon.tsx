import type { SVGProps } from "react";

export type IconName =
  | "logo"
  | "growth"
  | "vaccine"
  | "dosing"
  | "jaundice"
  | "bone"
  | "lung"
  | "sepsis"
  | "brain"
  | "cry"
  | "eye"
  | "ai"
  | "upload"
  | "download"
  | "alert"
  | "logout"
  | "plus"
  | "user";

const PATHS: Record<IconName, JSX.Element> = {
  logo: (
    <>
      <path d="M3 12h3l2 5 4-12 2 7 2-3h5" />
    </>
  ),
  growth: (
    <>
      <path d="M3 3v18h18" />
      <path d="M7 14l3-3 3 3 5-6" />
    </>
  ),
  vaccine: (
    <>
      <path d="M14 4l6 6" />
      <path d="M5 19l6-6" />
      <path d="M9 11l4 4" />
      <path d="M11 9l4 4" />
      <path d="M3 21l2-2" />
    </>
  ),
  dosing: (
    <>
      <rect x="3" y="9" width="14" height="6" rx="3" transform="rotate(45 10 12)" />
      <path d="M9 9l6 6" />
    </>
  ),
  jaundice: (
    <>
      <path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z" />
    </>
  ),
  bone: (
    <>
      <path d="M7 7a2 2 0 1 0-2 2l2 2 4-4-2-2a2 2 0 1 0-2 2" />
      <path d="M17 17a2 2 0 1 0 2-2l-2-2-4 4 2 2a2 2 0 1 0 2-2" />
    </>
  ),
  lung: (
    <>
      <path d="M12 3v8" />
      <path d="M12 7c0 4-1 6-4 7-2 .7-3-.5-3-2 0-3 1-6 3-8 2-1.5 4 0 4 3z" />
      <path d="M12 7c0 4 1 6 4 7 2 .7 3-.5 3-2 0-3-1-6-3-8-2-1.5-4 0-4 3z" />
    </>
  ),
  sepsis: (
    <>
      <path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10z" />
      <path d="M5 12h3l1.5-3 2 5 1.5-2h3.5" />
    </>
  ),
  brain: (
    <>
      <path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-1 5 3 3 0 0 0 1 5 3 3 0 0 0 3 3V4z" />
      <path d="M15 4a3 3 0 0 1 3 3 3 3 0 0 1 1 5 3 3 0 0 1-1 5 3 3 0 0 1-3 3V4z" />
    </>
  ),
  cry: (
    <>
      <path d="M3 12h2l2-4 3 8 3-10 2 6h6" />
    </>
  ),
  eye: (
    <>
      <path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7-10-7-10-7z" />
      <circle cx="12" cy="12" r="3" />
    </>
  ),
  ai: (
    <>
      <path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8z" />
      <path d="M18 14l.9 2.1L21 17l-2.1.9L18 20l-.9-2.1L15 17l2.1-.9z" />
    </>
  ),
  upload: (
    <>
      <path d="M12 16V4" />
      <path d="M8 8l4-4 4 4" />
      <path d="M4 20h16" />
    </>
  ),
  download: (
    <>
      <path d="M12 4v12" />
      <path d="M8 12l4 4 4-4" />
      <path d="M4 20h16" />
    </>
  ),
  alert: (
    <>
      <path d="M12 3l9 16H3z" />
      <path d="M12 10v4" />
      <circle cx="12" cy="17" r="0.6" fill="currentColor" />
    </>
  ),
  logout: (
    <>
      <path d="M15 4h4v16h-4" />
      <path d="M10 8l-4 4 4 4" />
      <path d="M6 12h10" />
    </>
  ),
  plus: (
    <>
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </>
  ),
  user: (
    <>
      <circle cx="12" cy="8" r="4" />
      <path d="M4 21c0-4 4-6 8-6s8 2 8 6" />
    </>
  ),
};

interface IconProps extends SVGProps<SVGSVGElement> {
  name: IconName;
  size?: number;
}

export function Icon({ name, size = 22, ...props }: IconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
      {...props}
    >
      {PATHS[name]}
    </svg>
  );
}
