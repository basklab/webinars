import { notFound } from "next/navigation";
import { db } from "@/db";
import { webinars } from "@/db/schema";
import { eq } from "drizzle-orm";
import { WebinarForm } from "@/components/WebinarForm";

export default async function EditWebinarPage({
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

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 mb-6">
        Редактирование вебинара
      </h1>
      <div className="bg-white rounded-xl shadow-sm p-6">
        <WebinarForm webinar={webinar} />
      </div>
    </div>
  );
}
