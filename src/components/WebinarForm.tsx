"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import type { Webinar } from "@/db/schema";

interface WebinarFormProps {
  webinar?: Webinar;
}

export function WebinarForm({ webinar }: WebinarFormProps) {
  const router = useRouter();
  const isEditing = !!webinar;

  const [title, setTitle] = useState(webinar?.title || "");
  const [description, setDescription] = useState(webinar?.description || "");
  const [date, setDate] = useState(webinar?.date || "");
  const [time, setTime] = useState(webinar?.time || "");
  const [duration, setDuration] = useState(webinar?.duration?.toString() || "60");
  const [maxParticipants, setMaxParticipants] = useState(
    webinar?.maxParticipants?.toString() || ""
  );
  const [link, setLink] = useState(webinar?.link || "");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    const payload = {
      title,
      description,
      date,
      time,
      duration: parseInt(duration, 10),
      maxParticipants: maxParticipants ? parseInt(maxParticipants, 10) : null,
      link: link || null,
    };

    try {
      const url = isEditing
        ? `/api/admin/webinars/${webinar.id}`
        : "/api/admin/webinars";
      const method = isEditing ? "PUT" : "POST";

      const response = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const data = await response.json();
        setError(data.error || "Произошла ошибка");
        return;
      }

      router.push("/admin");
      router.refresh();
    } catch (err) {
      setError("Произошла ошибка при сохранении");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm("Вы уверены, что хотите удалить этот вебинар?")) {
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`/api/admin/webinars/${webinar?.id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        const data = await response.json();
        setError(data.error || "Произошла ошибка при удалении");
        return;
      }

      router.push("/admin");
      router.refresh();
    } catch (err) {
      setError("Произошла ошибка при удалении");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6 max-w-2xl">
      <div>
        <label
          htmlFor="title"
          className="block text-sm font-medium text-slate-700 mb-1"
        >
          Название *
        </label>
        <input
          type="text"
          id="title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
          className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
          placeholder="Название вебинара"
        />
      </div>

      <div>
        <label
          htmlFor="description"
          className="block text-sm font-medium text-slate-700 mb-1"
        >
          Описание *
        </label>
        <textarea
          id="description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          required
          rows={4}
          className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors resize-none"
          placeholder="Описание вебинара"
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label
            htmlFor="date"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Дата *
          </label>
          <input
            type="date"
            id="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            required
            className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
          />
        </div>
        <div>
          <label
            htmlFor="time"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Время *
          </label>
          <input
            type="time"
            id="time"
            value={time}
            onChange={(e) => setTime(e.target.value)}
            required
            className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label
            htmlFor="duration"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Длительность (мин) *
          </label>
          <input
            type="number"
            id="duration"
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
            required
            min="1"
            className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
          />
        </div>
        <div>
          <label
            htmlFor="maxParticipants"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Макс. участников
          </label>
          <input
            type="number"
            id="maxParticipants"
            value={maxParticipants}
            onChange={(e) => setMaxParticipants(e.target.value)}
            min="1"
            className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
            placeholder="Без ограничений"
          />
        </div>
      </div>

      <div>
        <label
          htmlFor="link"
          className="block text-sm font-medium text-slate-700 mb-1"
        >
          Ссылка на вебинар (Zoom/Meet)
        </label>
        <input
          type="url"
          id="link"
          value={link}
          onChange={(e) => setLink(e.target.value)}
          className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors"
          placeholder="https://zoom.us/j/..."
        />
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-3 text-red-700 text-sm">
          {error}
        </div>
      )}

      <div className="flex gap-4">
        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white py-2 px-6 rounded-lg font-medium hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? "Сохранение..." : isEditing ? "Сохранить" : "Создать"}
        </button>

        {isEditing && (
          <button
            type="button"
            onClick={handleDelete}
            disabled={loading}
            className="bg-red-600 text-white py-2 px-6 rounded-lg font-medium hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Удалить
          </button>
        )}

        <button
          type="button"
          onClick={() => router.back()}
          className="bg-slate-200 text-slate-700 py-2 px-6 rounded-lg font-medium hover:bg-slate-300 transition-colors"
        >
          Отмена
        </button>
      </div>
    </form>
  );
}
