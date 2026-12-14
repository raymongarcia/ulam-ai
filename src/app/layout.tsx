import type { Metadata } from "next";
import { Archivo_Narrow, Bevan, Six_Caps } from "next/font/google";
import "./globals.css";

const sixCaps = Six_Caps({
  variable: "--font-six-caps",
  weight: "400",
  subsets: ["latin"],
  display: "swap",
});

const bevan = Bevan({
  variable: "--font-bevan",
  weight: "400",
  subsets: ["latin"],
  display: "swap",
});

const archivoNarrow = Archivo_Narrow({
  variable: "--font-archivo-narrow",
  weight: ["400", "600"],
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "Anong Ulam?",
  description: "Filipino meal recommendation and budget planner",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${sixCaps.variable} ${bevan.variable} ${archivoNarrow.variable}`}
    >
      <body>{children}</body>
    </html>
  );
}
