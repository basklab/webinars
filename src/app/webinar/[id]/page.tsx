import Link from "next/link";
import { notFound } from "next/navigation";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { eq, sql } from "drizzle-orm";
import { RegistrationForm } from "@/components/RegistrationForm";
import { CalendarButtons } from "@/components/CalendarButtons";

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString("ru-RU", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export const dynamic = "force-dynamic";

export default async function WebinarPage({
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
    .select({
      id: webinars.id,
      title: webinars.title,
      description: webinars.description,
      date: webinars.date,
      time: webinars.time,
      duration: webinars.duration,
      maxParticipants: webinars.maxParticipants,
      link: webinars.link,
      registrationCount: sql<number>`(SELECT COUNT(*) FROM registrations WHERE registrations.webinar_id = ${webinars.id})`,
    })
    .from(webinars)
    .where(eq(webinars.id, webinarId));

  if (!webinar) {
    notFound();
  }

  const isFull =
    webinar.maxParticipants !== null &&
    webinar.registrationCount >= webinar.maxParticipants;

  const isPast = new Date(`${webinar.date}T${webinar.time}`) < new Date();

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100">
      <header className="bg-white shadow-sm">
        <div className="max-w-4xl mx-auto px-4 py-6">
          <Link
            href="/"
            className="text-blue-600 hover:text-blue-700 text-sm flex items-center gap-1"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
            Назад к списку
          </Link>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-8">
        <div className="bg-white rounded-xl shadow-sm p-8 border border-slate-200">
          <h1 className="text-3xl font-bold text-slate-900">{webinar.title}</h1>

          <div className="flex flex-wrap items-center gap-4 mt-4 text-slate-600">
            <span className="flex items-center gap-2">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              {formatDate(webinar.date)}
            </span>
            <span className="flex items-center gap-2">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {webinar.time}, {webinar.duration} мин
            </span>
            {webinar.maxParticipants && (
              <span className="flex items-center gap-2">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
                {webinar.registrationCount} / {webinar.maxParticipants} участников
              </span>
            )}
          </div>

          <div className="mt-6 prose prose-slate max-w-none">
            <p className="text-slate-700 whitespace-pre-wrap">{webinar.description}</p>
          </div>

          <div className="mt-6">
            <CalendarButtons
              title={webinar.title}
              description={webinar.description}
              date={webinar.date}
              time={webinar.time}
              duration={webinar.duration}
              link={webinar.link}
            />
          </div>

          <hr className="my-8 border-slate-200" />

          {isPast ? (
            <div className="text-center py-8">
              <p className="text-slate-500 text-lg">Этот вебинар уже прошёл</p>
            </div>
          ) : isFull ? (
            <div className="text-center py-8">
              <p className="text-red-600 text-lg font-medium">
                К сожалению, все места заняты
              </p>
            </div>
          ) : (
            <div>
              <h2 className="text-xl font-semibold text-slate-900 mb-4">
                Регистрация на вебинар
              </h2>
              <RegistrationForm webinarId={webinar.id} />
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
