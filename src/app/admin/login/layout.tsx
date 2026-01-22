export default function LoginLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  // Override admin layout - login doesn't need navigation
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-800 to-slate-900">
      {children}
    </div>
  );
}
