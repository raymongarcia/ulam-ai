import Image from "next/image";
import { dishArt } from "@/lib/dishArt";

type DishArtProps = {
  dishId: string;
  className: string;
  /** Load straight away instead of when scrolled near. */
  eager?: boolean;
};

/** A dish's illustration. Decorative: the dish name is always next to it. Renders nothing if not drawn. */
export default function DishArt({ dishId, className, eager = false }: DishArtProps) {
  const src = dishArt(dishId);
  if (!src) return null;
  return (
    <Image src={src} alt="" width={400} height={400} loading={eager ? "eager" : "lazy"} draggable={false} className={className} />
  );
}
