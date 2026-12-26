"use client";

import { useEffect, useState } from "react";
import { Check, Share2 } from "lucide-react";
import { share, type SharePayload } from "@/lib/share";

type ShareButtonProps = {
  /** Built when pressed, so the link uses the address the app is open at. */
  payload: () => SharePayload;
  /** What is being shared, for screen readers: "Share Kare-Kare". */
  label: string;
  className: string;
  /** Show the word under or beside the icon. */
  showText?: boolean;
};

export default function ShareButton({ payload, label, className, showText = false }: ShareButtonProps) {
  const [isCopied, setIsCopied] = useState(false);

  useEffect(() => {
    if (!isCopied) return;
    const timer = window.setTimeout(() => setIsCopied(false), 2000);
    return () => window.clearTimeout(timer);
  }, [isCopied]);

  const handleClick = async () => setIsCopied((await share(payload())) === "copied");

  return (
    <button type="button" className={className} aria-label={label} onClick={handleClick}>
      {isCopied ? <Check aria-hidden="true" /> : <Share2 aria-hidden="true" />}
      {showText && <span aria-hidden="true">{isCopied ? "Copied" : "Share"}</span>}
      <span className="visually-hidden" role="status">{isCopied ? "Copied, ready to paste" : ""}</span>
    </button>
  );
}
