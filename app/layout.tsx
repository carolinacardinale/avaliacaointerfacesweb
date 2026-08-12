import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'SocialDash',
  description: 'Sistema Next.js com FastAPI, login, dashboard e cadastro de @ do Instagram.'
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR">
      <body>{children}</body>
    </html>
  );
}
