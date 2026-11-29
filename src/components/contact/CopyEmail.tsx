"use client";

import { useState } from "react";

/** The email line of the contact desk: the address opens the mail client, the button copies it. */
export function CopyEmail({ email }: { email: string }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(email);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // clipboard unavailable: the mailto link still works
    }
  };

  return (
    // the copy button wraps under the address on a narrow phone rather than breaking the address
    <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-3">
      <a href={`mailto:${email}`} className="display whitespace-nowrap text-[clamp(18px,2vw,26px)] leading-tight text-white transition-colors hover:text-accent">
        {email}
      </a>
      <button
        type="button"
        onClick={copy}
        aria-label={copied ? "Email address copied" : "Copy email address"}
        className="text-label-xs grid h-11 shrink-0 grid-flow-col place-items-center gap-2 border border-zinc-700 px-3 text-zinc-300 transition-colors shape-sm hover:border-accent hover:text-accent"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          {copied ? (
            <polyline points="20 6 9 17 4 12" />
          ) : (
            <>
              <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
              <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
            </>
          )}
        </svg>
        <span aria-live="polite">{copied ? "Copied" : "Copy"}</span>
      </button>
    </div>
  );
}
