"use client";

import { useEffect, useEffectEvent, useRef, useState } from "react";
import { ChevronDown, Pause, Play, Volume2, VolumeX } from "lucide-react";
import { FEED_VIDEO, FEED_VIDEO_INDEX } from "@/lib/feedVideo";
import { prefersReducedMotion } from "@/lib/motion";

/** The feed's opening card: a short reel that loops without sound until the user asks for it. */
export default function FeedVideo({ onNext }: { onNext: () => void }) {
  const video = useRef<HTMLVideoElement>(null);
  /** True while the video should stay still: reduced motion is on, or the user paused it. */
  const heldStill = useRef(false);
  const isOnScreen = useRef(false);
  const [src, setSrc] = useState(FEED_VIDEO.src);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(true);

  // If the browser refuses to autoplay, the poster and the Play button remain.
  const play = () => video.current?.play().catch(() => {});

  useEffect(() => {
    const player = video.current;
    if (!player) return;
    heldStill.current = prefersReducedMotion();
    const observer = new IntersectionObserver(
      ([entry]) => {
        isOnScreen.current = entry.isIntersecting;
        if (!entry.isIntersecting) player.pause();
        else if (!heldStill.current) player.play().catch(() => {});
      },
      { threshold: 0.6 },
    );
    observer.observe(player);
    return () => observer.disconnect();
  }, []);

  /**
   * iPhones ask for a video in pieces and refuse it when the host sends the whole file instead, as
   * Cloudflare's static files do (ADR 0008). Then download it once and play that copy.
   */
  const handleError = async () => {
    if (src !== FEED_VIDEO.src) return;
    try {
      const response = await fetch(FEED_VIDEO.src);
      if (response.ok) setSrc(URL.createObjectURL(await response.blob()));
    } catch {
      // Offline: the poster stays.
    }
  };

  // The refusal can come before the card is on the page, when no error event reaches us.
  const checkForEarlyError = useEffectEvent(() => {
    if (video.current?.error) handleError();
  });
  useEffect(() => checkForEarlyError(), []);

  useEffect(() => {
    if (src === FEED_VIDEO.src) return;
    if (isOnScreen.current && !heldStill.current) video.current?.play().catch(() => {});
    return () => URL.revokeObjectURL(src);
  }, [src]);

  const togglePlay = () => {
    heldStill.current = isPlaying;
    if (isPlaying) video.current?.pause();
    else play();
  };

  /** Tapping the picture starts a still video with sound, and otherwise switches the sound. */
  const handleTap = () => {
    setIsMuted(isPlaying && !isMuted);
    if (!isPlaying) togglePlay();
  };

  const hint = !isPlaying ? "Tap to play with sound." : isMuted ? "Tap for sound." : "Tap to mute.";

  return (
    <article
      className="reel reel--ink reel--video"
      data-index={FEED_VIDEO_INDEX}
      aria-label="Video: pork barbecue on the grill, lumpia, chicken adobo and sinigang"
      aria-posinset={1}
      aria-setsize={-1}
    >
      <video
        ref={video}
        className="reel__video"
        src={src}
        onError={handleError}
        poster={FEED_VIDEO.poster}
        width={720}
        height={1280}
        preload="metadata"
        muted={isMuted}
        loop
        playsInline
        onPlay={() => setIsPlaying(true)}
        onPause={() => setIsPlaying(false)}
        onClick={handleTap}
      />
      <p className="reel__hint">{hint} Swipe up for your first ulam.</p>
      <div className="reel__rail">
        <button type="button" className="rail-btn" aria-pressed={!isMuted} aria-label="Sound" onClick={() => setIsMuted(!isMuted)}>
          {isMuted ? <VolumeX aria-hidden="true" /> : <Volume2 aria-hidden="true" />}
          <span aria-hidden="true">Sound</span>
        </button>
        <button type="button" className="rail-btn" aria-label={isPlaying ? "Pause video" : "Play video"} onClick={togglePlay}>
          {isPlaying ? <Pause aria-hidden="true" /> : <Play aria-hidden="true" />}
          <span aria-hidden="true">{isPlaying ? "Pause" : "Play"}</span>
        </button>
        <button type="button" className="rail-btn" aria-label="First dish" onClick={onNext}>
          <ChevronDown aria-hidden="true" />
          <span aria-hidden="true">Next</span>
        </button>
      </div>
    </article>
  );
}
