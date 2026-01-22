import { NextRequest, NextResponse } from "next/server";
import { db } from "@/db";
import { webinars } from "@/db/schema";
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

    return NextResponse.json(webinar);
  } catch (error) {
    console.error("Get webinar error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка сервера" },
      { status: 500 }
    );
  }
}

export async function PUT(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params;
    const webinarId = parseInt(id, 10);

    if (isNaN(webinarId)) {
      return NextResponse.json({ error: "Некорректный ID" }, { status: 400 });
    }

    const body = await request.json();
    const { title, description, date, time, duration, maxParticipants, link } = body;

    if (!title || !description || !date || !time || !duration) {
      return NextResponse.json(
        { error: "Заполните все обязательные поля" },
        { status: 400 }
      );
    }

    const [updated] = await db
      .update(webinars)
      .set({
        title,
        description,
        date,
        time,
        duration,
        maxParticipants: maxParticipants || null,
        link: link || null,
      })
      .where(eq(webinars.id, webinarId))
      .returning();

    if (!updated) {
      return NextResponse.json({ error: "Вебинар не найден" }, { status: 404 });
    }

    return NextResponse.json(updated);
  } catch (error) {
    console.error("Update webinar error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка при обновлении" },
      { status: 500 }
    );
  }
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params;
    const webinarId = parseInt(id, 10);

    if (isNaN(webinarId)) {
      return NextResponse.json({ error: "Некорректный ID" }, { status: 400 });
    }

    const [deleted] = await db
      .delete(webinars)
      .where(eq(webinars.id, webinarId))
      .returning();

    if (!deleted) {
      return NextResponse.json({ error: "Вебинар не найден" }, { status: 404 });
    }

    return NextResponse.json({ success: true });
  } catch (error) {
    console.error("Delete webinar error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка при удалении" },
      { status: 500 }
    );
  }
}
