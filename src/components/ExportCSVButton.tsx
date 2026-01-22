"use client";

interface ExportCSVButtonProps {
  webinarId: number;
  webinarTitle: string;
}

export function ExportCSVButton({ webinarId, webinarTitle }: ExportCSVButtonProps) {
  const handleExport = async () => {
    try {
      const response = await fetch(`/api/admin/webinars/${webinarId}/export`);

      if (!response.ok) {
        alert("Ошибка при экспорте");
        return;
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const safeTitle = webinarTitle.replace(/[^a-zA-Zа-яА-Я0-9]/g, "_");
      a.download = `${safeTitle}_participants.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err) {
      alert("Ошибка при экспорте");
    }
  };

  return (
    <button
      onClick={handleExport}
      className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors text-sm flex items-center gap-2"
    >
      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
      </svg>
      Экспорт CSV
    </button>
  );
}
