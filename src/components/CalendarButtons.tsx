"use client";

interface CalendarButtonsProps {
  title: string;
  description: string;
  date: string;
  time: string;
  duration: number;
  link: string | null;
}

export function CalendarButtons({
  title,
  description,
  date,
  time,
  duration,
  link,
}: CalendarButtonsProps) {
  const startDateTime = new Date(`${date}T${time}`);
  const endDateTime = new Date(startDateTime.getTime() + duration * 60000);

  const formatDateTimeForGoogle = (dt: Date) => {
    return dt.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  };

  const formatDateTimeForICS = (dt: Date) => {
    return dt.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  };

  const googleCalendarUrl = () => {
    const params = new URLSearchParams({
      action: "TEMPLATE",
      text: title,
      details: `${description}${link ? `\n\nСсылка на вебинар: ${link}` : ""}`,
      dates: `${formatDateTimeForGoogle(startDateTime)}/${formatDateTimeForGoogle(endDateTime)}`,
    });
    return `https://calendar.google.com/calendar/render?${params.toString()}`;
  };

  const downloadICS = () => {
    const icsContent = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//Webinar Schedule App//EN",
      "BEGIN:VEVENT",
      `DTSTART:${formatDateTimeForICS(startDateTime)}`,
      `DTEND:${formatDateTimeForICS(endDateTime)}`,
      `SUMMARY:${title}`,
      `DESCRIPTION:${description.replace(/\n/g, "\\n")}${link ? `\\n\\nСсылка: ${link}` : ""}`,
      `URL:${link || ""}`,
      "END:VEVENT",
      "END:VCALENDAR",
    ].join("\r\n");

    const blob = new Blob([icsContent], { type: "text/calendar;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${title.replace(/[^a-zA-Zа-яА-Я0-9]/g, "_")}.ics`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-wrap gap-3">
      <a
        href={googleCalendarUrl()}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-2 px-4 py-2 bg-white border border-slate-300 rounded-lg text-slate-700 hover:bg-slate-50 transition-colors text-sm font-medium"
      >
        <svg className="w-4 h-4" viewBox="0 0 24 24" fill="currentColor">
          <path d="M19.5 3h-3V1.5a.75.75 0 00-1.5 0V3h-6V1.5a.75.75 0 00-1.5 0V3h-3A2.25 2.25 0 002.25 5.25v15a2.25 2.25 0 002.25 2.25h15a2.25 2.25 0 002.25-2.25v-15A2.25 2.25 0 0019.5 3zm.75 17.25a.75.75 0 01-.75.75h-15a.75.75 0 01-.75-.75V9h16.5v11.25zm0-12.75H3.75v-2.25a.75.75 0 01.75-.75h3V6a.75.75 0 001.5 0V4.5h6V6a.75.75 0 001.5 0V4.5h3a.75.75 0 01.75.75v2.25z" />
        </svg>
        Google Calendar
      </a>
      <button
        onClick={downloadICS}
        className="inline-flex items-center gap-2 px-4 py-2 bg-white border border-slate-300 rounded-lg text-slate-700 hover:bg-slate-50 transition-colors text-sm font-medium"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
        </svg>
        Скачать .ics
      </button>
    </div>
  );
}
