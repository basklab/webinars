import Link from "next/link";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { desc, eq, sql, gte } from "drizzle-orm";

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export const dynamic = "force-dynamic";

export default async function Home() {
  const today = new Date().toISOString().split("T")[0];

  const webinarList = await db
    .select({
      id: webinars.id,
      title: webinars.title,
      description: webinars.description,
      date: webinars.date,
      time: webinars.time,
      duration: webinars.duration,
      maxParticipants: webinars.maxParticipants,
      registrationCount: sql<number>`(SELECT COUNT(*) FROM registrations WHERE registrations.webinar_id = ${webinars.id})`,
    })
    .from(webinars)
    .where(gte(webinars.date, today))
    .orderBy(webinars.date, webinars.time);

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100">
      <header className="bg-white shadow-sm">
        <div className="max-w-4xl mx-auto px-4 py-6">
          <h1 className="text-2xl font-bold text-slate-900">Вебинары</h1>
          <p className="text-slate-600 mt-1">Выберите вебинар и зарегистрируйтесь</p>
          <div className="flex flex-wrap gap-2 mt-4">
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">Next.js 16</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">React 19</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">TypeScript</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">Tailwind CSS</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">Drizzle ORM</span>
            <span className="px-2 py-1 bg-slate-100 text-slate-700 rounded text-xs font-medium">SQLite</span>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-8">
        {webinarList.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-slate-500 text-lg">Пока нет запланированных вебинаров</p>
          </div>
        ) : (
          <div className="grid gap-4">
            {webinarList.map((webinar) => {
              const isFull =
                webinar.maxParticipants !== null &&
                webinar.registrationCount >= webinar.maxParticipants;

              return (
                <Link
                  key={webinar.id}
                  href={`/webinar/${webinar.id}`}
                  className="block bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow p-6 border border-slate-200"
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h2 className="text-xl font-semibold text-slate-900">
                        {webinar.title}
                      </h2>
                      <p className="text-slate-600 mt-2 line-clamp-2">
                        {webinar.description}
                      </p>
                      <div className="flex items-center gap-4 mt-4 text-sm text-slate-500">
                        <span className="flex items-center gap-1">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                          </svg>
                          {formatDate(webinar.date)}
                        </span>
                        <span className="flex items-center gap-1">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                          {webinar.time}
                        </span>
                        <span className="flex items-center gap-1">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                          {webinar.duration} мин
                        </span>
                      </div>
                    </div>
                    <div className="ml-4 text-right">
                      {isFull ? (
                        <span className="inline-block px-3 py-1 bg-red-100 text-red-700 rounded-full text-sm font-medium">
                          Мест нет
                        </span>
                      ) : webinar.maxParticipants ? (
                        <span className="inline-block px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                          {webinar.maxParticipants - webinar.registrationCount} мест
                        </span>
                      ) : null}
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </main>

      <footer className="max-w-4xl mx-auto px-4 py-8 text-center text-slate-500 text-sm">
        <Link href="/admin" className="hover:text-slate-700">
          Панель администратора
        </Link>
      </footer>
    </div>
  );
}
