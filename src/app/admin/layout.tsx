import Link from "next/link";

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-slate-100">
      <nav className="bg-slate-800 text-white shadow-lg">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-8">
              <Link href="/admin" className="font-bold text-lg">
                Админ-панель
              </Link>
              <div className="flex gap-4">
                <Link
                  href="/admin"
                  className="hover:text-slate-300 transition-colors"
                >
                  Вебинары
                </Link>
                <Link
                  href="/admin/webinars/new"
                  className="hover:text-slate-300 transition-colors"
                >
                  Создать вебинар
                </Link>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <Link href="/" className="text-slate-300 hover:text-white transition-colors text-sm">
                На сайт
              </Link>
              <form action="/api/admin/logout" method="POST">
                <button
                  type="submit"
                  className="bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded-lg text-sm transition-colors"
                >
                  Выйти
                </button>
              </form>
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-6xl mx-auto px-4 py-8">{children}</main>
    </div>
  );
}
