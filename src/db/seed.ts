import { db } from "./index";
import { webinars, registrations } from "./schema";

async function seed() {
  console.log("Seeding database...");

  // Clear existing data
  await db.delete(registrations);
  await db.delete(webinars);

  // Create webinars
  const now = new Date();
  const tomorrow = new Date(now);
  tomorrow.setDate(tomorrow.getDate() + 1);

  const nextWeek = new Date(now);
  nextWeek.setDate(nextWeek.getDate() + 7);

  const in2Weeks = new Date(now);
  in2Weeks.setDate(in2Weeks.getDate() + 14);

  const yesterday = new Date(now);
  yesterday.setDate(yesterday.getDate() - 1);

  const formatDate = (d: Date) => d.toISOString().split("T")[0];

  const [webinar1] = await db
    .insert(webinars)
    .values({
      title: "Введение в React 19",
      description:
        "Узнайте о новых возможностях React 19: Server Components, Actions, новые хуки use() и useFormStatus(). Разберём практические примеры и лучшие практики миграции с предыдущих версий.",
      date: formatDate(tomorrow),
      time: "19:00",
      duration: 90,
      maxParticipants: 100,
      link: "https://zoom.us/j/123456789",
      createdAt: new Date().toISOString(),
    })
    .returning();

  const [webinar2] = await db
    .insert(webinars)
    .values({
      title: "TypeScript для продвинутых",
      description:
        "Глубокое погружение в систему типов TypeScript. Условные типы, mapped types, template literal types, infer и другие продвинутые техники. После вебинара вы сможете писать сложные типы как профи.",
      date: formatDate(nextWeek),
      time: "18:00",
      duration: 120,
      maxParticipants: 50,
      link: "https://meet.google.com/abc-defg-hij",
      createdAt: new Date().toISOString(),
    })
    .returning();

  const [webinar3] = await db
    .insert(webinars)
    .values({
      title: "Архитектура современных веб-приложений",
      description:
        "Обсудим микрофронтенды, монорепозитории, Server-Side Rendering vs Static Generation, Edge Computing. Как выбрать правильную архитектуру для вашего проекта.",
      date: formatDate(in2Weeks),
      time: "17:00",
      duration: 60,
      maxParticipants: null, // Unlimited
      link: null,
      createdAt: new Date().toISOString(),
    })
    .returning();

  const [webinar4] = await db
    .insert(webinars)
    .values({
      title: "Основы Next.js (прошедший)",
      description: "Вводный вебинар по Next.js 14. App Router, Server Components, Data Fetching.",
      date: formatDate(yesterday),
      time: "19:00",
      duration: 90,
      maxParticipants: 30,
      link: "https://zoom.us/j/987654321",
      createdAt: new Date().toISOString(),
    })
    .returning();

  console.log("Created webinars:", [webinar1, webinar2, webinar3, webinar4].map((w) => w.title));

  // Create registrations
  const mockUsers = [
    { name: "Алексей Иванов", email: "alexey@example.com" },
    { name: "Мария Петрова", email: "maria@example.com" },
    { name: "Дмитрий Сидоров", email: "dmitry@example.com" },
    { name: "Елена Козлова", email: "elena@example.com" },
    { name: "Андрей Новиков", email: "andrey@example.com" },
    { name: "Ольга Морозова", email: "olga@example.com" },
    { name: "Сергей Волков", email: "sergey@example.com" },
    { name: "Анна Соколова", email: "anna@example.com" },
    { name: "Игорь Лебедев", email: "igor@example.com" },
    { name: "Наталья Кузнецова", email: "natalia@example.com" },
  ];

  // Register users for webinar 1 (React 19)
  for (let i = 0; i < 7; i++) {
    await db.insert(registrations).values({
      webinarId: webinar1.id,
      name: mockUsers[i].name,
      email: mockUsers[i].email,
      createdAt: new Date(Date.now() - Math.random() * 86400000 * 3).toISOString(),
    });
  }

  // Register users for webinar 2 (TypeScript)
  for (let i = 2; i < 6; i++) {
    await db.insert(registrations).values({
      webinarId: webinar2.id,
      name: mockUsers[i].name,
      email: mockUsers[i].email,
      createdAt: new Date(Date.now() - Math.random() * 86400000 * 2).toISOString(),
    });
  }

  // Register users for webinar 3 (Architecture)
  for (let i = 0; i < 3; i++) {
    await db.insert(registrations).values({
      webinarId: webinar3.id,
      name: mockUsers[i].name,
      email: mockUsers[i].email,
      createdAt: new Date(Date.now() - Math.random() * 86400000).toISOString(),
    });
  }

  // Register users for past webinar
  for (let i = 5; i < 10; i++) {
    await db.insert(registrations).values({
      webinarId: webinar4.id,
      name: mockUsers[i].name,
      email: mockUsers[i].email,
      createdAt: new Date(Date.now() - 86400000 * 5 - Math.random() * 86400000 * 3).toISOString(),
    });
  }

  console.log("Created registrations for all webinars");
  console.log("\nSeed completed!");
  console.log("\nSummary:");
  console.log("- Webinar 1 (React 19): 7 registrations");
  console.log("- Webinar 2 (TypeScript): 4 registrations");
  console.log("- Webinar 3 (Architecture): 3 registrations");
  console.log("- Webinar 4 (Past - Next.js): 5 registrations");
}

seed()
  .then(() => process.exit(0))
  .catch((err) => {
    console.error("Seed failed:", err);
    process.exit(1);
  });
