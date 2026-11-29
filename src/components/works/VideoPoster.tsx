"use client";

import { useState } from "react";
import Image from "next/image";

// A case's YouTube video as a poster: the video's own thumbnail, graded like the match-card photos,
// with a play button. The player (about 1 MB, and the cookies YouTube sets) loads only when someone
// presses play. Without JavaScript the poster is a plain link to the video on YouTube.

export function VideoPoster({ id, params, title }: { id: string; params: string; title: string }) {
  const [playing, setPlaying] = useState(false);
  if (playing)
    return (
      <div className="shape-lg relative aspect-video overflow-clip bg-black">
        <iframe
          src={`https://www.youtube-nocookie.com/embed/${id}?${params}&autoplay=1`}
          title={`Video: ${title}`}
          allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen"
          allowFullScreen
          className="absolute inset-0 h-full w-full"
        />
      </div>
    );
  return (
    <a
      href={`https://www.youtube.com/watch?v=${id}`}
      onClick={(e) => {
        e.preventDefault();
        setPlaying(true);
      }}
      className="photo-develop shape-lg group relative block aspect-video overflow-clip bg-zinc-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      <Image
        src={`https://i.ytimg.com/vi/${id}/hqdefault.jpg`}
        alt=""
        fill
        unoptimized
        sizes="(max-width: 1024px) 100vw, 760px"
        className="photo-img object-cover brightness-[.85] contrast-[1.12] grayscale transition-[filter,transform] duration-700 ease-out group-hover:scale-[1.03] group-hover:brightness-100 group-hover:grayscale-0 group-focus-visible:grayscale-0"
      />
      <span
        aria-hidden="true"
        className="photo-wash absolute inset-0 bg-[linear-gradient(20deg,rgba(255,0,127,0.85),rgba(255,0,127,0.25)_45%,transparent_75%)] mix-blend-multiply transition-opacity duration-700 group-hover:opacity-0 group-focus-visible:opacity-0"
      />
      <span className="absolute inset-0 grid place-items-center">
        <span className="btn btn-primary gap-3 px-5">
          <svg aria-hidden="true" viewBox="0 0 10 12" className="size-3 fill-current">
            <path d="M0 0l10 6-10 6z" />
          </svg>
          Play video<span className="sr-only">: {title}</span>
        </span>
      </span>
    </a>
  );
}
