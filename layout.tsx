import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "Tươi Mỗi Ngày | Data Analytics Agent",
  description: "Chạy trực tiếp bốn Skill phân tích bán hàng và hạn sử dụng của DA301 Đề 07.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="vi"><body>{children}</body></html>;
}
