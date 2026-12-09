import React from "react";
import {AbsoluteFill} from "remotion";
import {theme} from "./theme";

// Optional wrapper for a segment: sets the background from theme tokens.
// Segments can use this or their own AbsoluteFill.
export const SegmentShell: React.FC<{children: React.ReactNode; bg?: string}> = ({
  children,
  bg,
}) => {
  return (
    <AbsoluteFill style={{backgroundColor: bg ?? theme.bg}}>{children}</AbsoluteFill>
  );
};
