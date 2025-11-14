import { type ReactNode } from 'react';
import '../styles/panels.css';

type LayoutProps = {
  children: ReactNode;
};

const Layout = ({ children }: LayoutProps) => (
  <div className="app-shell">
    <main className="app-stack">{children}</main>
  </div>
);

export default Layout;
