import Link from "next/link";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { desc, sql } from "drizzle-orm";

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export const dynamic = "force-dynamic";

export default async function AdminDashboard() {
  const webinarList = await db
    .select({
      id: webinars.id,
      title: webinars.title,
      date: webinars.date,
      time: webinars.time,
      maxParticipants: webinars.maxParticipants,
      registrationCount: sql<number>`(SELECT COUNT(*) FROM registrations WHERE registrations.webinar_id = ${webinars.id})`,
    })
    .from(webinars)
    .orderBy(desc(webinars.date), desc(webinars.time));

  const today = new Date().toISOString().split("T")[0];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-slate-900">Все вебинары</h1>
        <Link
          href="/admin/webinars/new"
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
        >
          + Создать вебинар
        </Link>
      </div>

      {webinarList.length === 0 ? (
        <div className="bg-white rounded-xl shadow-sm p-12 text-center">
          <p className="text-slate-500">Вебинаров пока нет</p>
          <Link
            href="/admin/webinars/new"
            className="inline-block mt-4 text-blue-600 hover:text-blue-700"
          >
            Создать первый вебинар
          </Link>
        </div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm overflow-hidden">
          <table className="w-full">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Название
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Дата
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Время
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Участники
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Статус
                </th>
                <th className="text-right px-6 py-3 text-sm font-medium text-slate-600">
                  Действия
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {webinarList.map((webinar) => {
                const isPast = webinar.date < today;
                const isFull =
                  webinar.maxParticipants !== null &&
                  webinar.registrationCount >= webinar.maxParticipants;

                return (
                  <tr key={webinar.id} className={isPast ? "bg-slate-50" : ""}>
                    <td className="px-6 py-4">
                      <span
                        className={`font-medium ${isPast ? "text-slate-500" : "text-slate-900"}`}
                      >
                        {webinar.title}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-slate-600">
                      {formatDate(webinar.date)}
                    </td>
                    <td className="px-6 py-4 text-slate-600">{webinar.time}</td>
                    <td className="px-6 py-4 text-slate-600">
                      {webinar.registrationCount}
                      {webinar.maxParticipants && ` / ${webinar.maxParticipants}`}
                    </td>
                    <td className="px-6 py-4">
                      {isPast ? (
                        <span className="inline-block px-2 py-1 bg-slate-200 text-slate-600 rounded text-xs">
                          Прошёл
                        </span>
                      ) : isFull ? (
                        <span className="inline-block px-2 py-1 bg-red-100 text-red-700 rounded text-xs">
                          Мест нет
                        </span>
                      ) : (
                        <span className="inline-block px-2 py-1 bg-green-100 text-green-700 rounded text-xs">
                          Активен
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <div className="flex justify-end gap-2">
                        <Link
                          href={`/admin/webinars/${webinar.id}`}
                          className="text-blue-600 hover:text-blue-700 text-sm"
                        >
                          Участники
                        </Link>
                        <Link
                          href={`/admin/webinars/${webinar.id}/edit`}
                          className="text-slate-600 hover:text-slate-700 text-sm"
                        >
                          Изменить
                        </Link>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
