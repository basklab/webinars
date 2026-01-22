import { NextRequest, NextResponse } from "next/server";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { eq } from "drizzle-orm";

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params;
    const webinarId = parseInt(id, 10);

    if (isNaN(webinarId)) {
      return NextResponse.json({ error: "Некорректный ID" }, { status: 400 });
    }

    const [webinar] = await db
      .select()
      .from(webinars)
      .where(eq(webinars.id, webinarId));

    if (!webinar) {
      return NextResponse.json({ error: "Вебинар не найден" }, { status: 404 });
    }

    const registrationList = await db
      .select()
      .from(registrations)
      .where(eq(registrations.webinarId, webinarId));

    // Create CSV content
    const headers = ["#", "Имя", "Email", "Дата регистрации"];
    const rows = registrationList.map((reg, index) => [
      index + 1,
      reg.name,
      reg.email,
      new Date(reg.createdAt).toLocaleString("ru-RU"),
    ]);

    const csvContent = [
      headers.join(","),
      ...rows.map((row) =>
        row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(",")
      ),
    ].join("\n");

    // Add BOM for Excel compatibility with UTF-8
    const bom = "\uFEFF";
    const csvWithBom = bom + csvContent;

    return new NextResponse(csvWithBom, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": `attachment; filename="participants.csv"`,
      },
    });
  } catch (error) {
    console.error("Export error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка при экспорте" },
      { status: 500 }
    );
  }
}
