import { NextRequest, NextResponse } from "next/server";
import { db } from "@/db";
import { webinars } from "@/db/schema";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { title, description, date, time, duration, maxParticipants, link } = body;

    if (!title || !description || !date || !time || !duration) {
      return NextResponse.json(
        { error: "Заполните все обязательные поля" },
        { status: 400 }
      );
    }

    const [newWebinar] = await db
      .insert(webinars)
      .values({
        title,
        description,
        date,
        time,
        duration,
        maxParticipants: maxParticipants || null,
        link: link || null,
        createdAt: new Date().toISOString(),
      })
      .returning();

    return NextResponse.json(newWebinar);
  } catch (error) {
    console.error("Create webinar error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка при создании вебинара" },
      { status: 500 }
    );
  }
}
