import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { SITE } from "@/data/psypost";
import "./globals.css";
import "@/components/sites/psypost/psypost.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: SITE.title,
  description: SITE.description,
  metadataBase: new URL(SITE.canonical),
  alternates: { canonical: SITE.canonical },
  openGraph: {
    title: SITE.title,
    description: SITE.description,
    url: SITE.canonical,
    siteName: "PsyPost",
    type: "website",
    images: [
      {
        url: SITE.ogImage,
        width: SITE.ogImageWidth,
        height: SITE.ogImageHeight,
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    site: SITE.twitterSite,
  },
  icons: {
    icon: [
      { url: "/sites/psypost/favicon-32x32.png", sizes: "32x32" },
      { url: "/sites/psypost/favicon-192x192.png", sizes: "192x192" },
    ],
    apple: "/sites/psypost/apple-touch-icon-180x180.png",
  },
  other: {
    "theme-color": SITE.themeColor,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en-US" className={`${geistSans.variable} ${geistMono.variable}`}>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin=""
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;700&family=Archivo+Black&family=Source+Serif+Pro:wght@300;400;500;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className={`${geistSans.variable} ${geistMono.variable}`}>
        {children}
      </body>
    </html>
  );
}
