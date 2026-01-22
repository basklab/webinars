import { NextRequest, NextResponse } from "next/server";
import { db } from "@/db";
import { webinars, registrations } from "@/db/schema";
import { eq, sql } from "drizzle-orm";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { webinarId, name, email } = body;

    if (!webinarId || !name || !email) {
      return NextResponse.json(
        { error: "Все поля обязательны для заполнения" },
        { status: 400 }
      );
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return NextResponse.json(
        { error: "Некорректный email адрес" },
        { status: 400 }
      );
    }

    const [webinar] = await db
      .select({
        id: webinars.id,
        maxParticipants: webinars.maxParticipants,
        date: webinars.date,
        time: webinars.time,
        registrationCount: sql<number>`(SELECT COUNT(*) FROM registrations WHERE registrations.webinar_id = ${webinars.id})`,
      })
      .from(webinars)
      .where(eq(webinars.id, webinarId));

    if (!webinar) {
      return NextResponse.json(
        { error: "Вебинар не найден" },
        { status: 404 }
      );
    }

    const webinarDateTime = new Date(`${webinar.date}T${webinar.time}`);
    if (webinarDateTime < new Date()) {
      return NextResponse.json(
        { error: "Вебинар уже прошёл" },
        { status: 400 }
      );
    }

    if (
      webinar.maxParticipants !== null &&
      webinar.registrationCount >= webinar.maxParticipants
    ) {
      return NextResponse.json(
        { error: "Все места на вебинар заняты" },
        { status: 400 }
      );
    }

    const existingRegistrations = await db
      .select()
      .from(registrations)
      .where(eq(registrations.webinarId, webinarId));

    const alreadyRegistered = existingRegistrations.some(
      (reg) => reg.email.toLowerCase() === email.toLowerCase()
    );

    if (alreadyRegistered) {
      return NextResponse.json(
        { error: "Этот email уже зарегистрирован на данный вебинар" },
        { status: 400 }
      );
    }

    await db.insert(registrations).values({
      webinarId,
      name: name.trim(),
      email: email.trim().toLowerCase(),
      createdAt: new Date().toISOString(),
    });

    return NextResponse.json({ success: true });
  } catch (error) {
    console.error("Registration error:", error);
    return NextResponse.json(
      { error: "Произошла ошибка сервера" },
      { status: 500 }
    );
  }
}
