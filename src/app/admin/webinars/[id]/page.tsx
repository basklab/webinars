import Link from "next/link";
import { notFound } from "next/navigation";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { eq, desc } from "drizzle-orm";
import { ExportCSVButton } from "@/components/ExportCSVButton";

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function formatDateTime(isoStr: string): string {
  const date = new Date(isoStr);
  return date.toLocaleString("ru-RU", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export const dynamic = "force-dynamic";

export default async function WebinarRegistrationsPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const webinarId = parseInt(id, 10);

  if (isNaN(webinarId)) {
    notFound();
  }

  const [webinar] = await db
    .select()
    .from(webinars)
    .where(eq(webinars.id, webinarId));

  if (!webinar) {
    notFound();
  }

  const registrationList = await db
    .select()
    .from(registrations)
    .where(eq(registrations.webinarId, webinarId))
    .orderBy(desc(registrations.createdAt));

  return (
    <div>
      <div className="mb-6">
        <Link
          href="/admin"
          className="text-blue-600 hover:text-blue-700 text-sm flex items-center gap-1 mb-4"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          Назад к списку
        </Link>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">{webinar.title}</h1>
            <p className="text-slate-600 mt-1">
              {formatDate(webinar.date)} в {webinar.time}
            </p>
          </div>
          <div className="flex gap-2">
            <ExportCSVButton webinarId={webinar.id} webinarTitle={webinar.title} />
            <Link
              href={`/admin/webinars/${webinar.id}/edit`}
              className="bg-slate-200 text-slate-700 px-4 py-2 rounded-lg hover:bg-slate-300 transition-colors text-sm"
            >
              Редактировать
            </Link>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 bg-slate-50">
          <h2 className="font-semibold text-slate-900">
            Участники ({registrationList.length}
            {webinar.maxParticipants && ` / ${webinar.maxParticipants}`})
          </h2>
        </div>

        {registrationList.length === 0 ? (
          <div className="px-6 py-12 text-center text-slate-500">
            Пока нет регистраций
          </div>
        ) : (
          <table className="w-full">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  #
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Имя
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Email
                </th>
                <th className="text-left px-6 py-3 text-sm font-medium text-slate-600">
                  Дата регистрации
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {registrationList.map((reg, index) => (
                <tr key={reg.id}>
                  <td className="px-6 py-4 text-slate-500">{index + 1}</td>
                  <td className="px-6 py-4 font-medium text-slate-900">
                    {reg.name}
                  </td>
                  <td className="px-6 py-4 text-slate-600">{reg.email}</td>
                  <td className="px-6 py-4 text-slate-500 text-sm">
                    {formatDateTime(reg.createdAt)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
