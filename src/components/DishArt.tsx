import Image from "next/image";
import { dishArt } from "@/lib/dishArt";

type DishArtProps = {
  dishId: string;
  className: string;
  /** How wide the picture is shown, so the browser fetches a render of about that size. */
  sizes: string;
  /** Load straight away instead of when scrolled near. */
  eager?: boolean;
};

/** A dish's picture. Decorative: the dish name is always next to it. Renders nothing if there is none. */
export default function DishArt({ dishId, className, sizes, eager = false }: DishArtProps) {
  const art = dishArt(dishId);
  if (!art) return null;
  return (
    <Image
      src={art.src}
      alt=""
      width={400}
      height={400}
      sizes={sizes}
      loading={eager ? "eager" : "lazy"}
      draggable={false}
      data-kind={art.kind}
      className={className}
    />
  );
}
