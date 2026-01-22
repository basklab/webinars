import { sqliteTable, text, integer } from "drizzle-orm/sqlite-core";

export const webinars = sqliteTable("webinars", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  title: text("title").notNull(),
  description: text("description").notNull(),
  date: text("date").notNull(), // ISO date string
  time: text("time").notNull(), // HH:MM format
  duration: integer("duration").notNull(), // in minutes
  maxParticipants: integer("max_participants"),
  link: text("link"), // Zoom/Meet link
  createdAt: text("created_at").notNull().default(new Date().toISOString()),
});

export const registrations = sqliteTable("registrations", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  webinarId: integer("webinar_id")
    .notNull()
    .references(() => webinars.id, { onDelete: "cascade" }),
  name: text("name").notNull(),
  email: text("email").notNull(),
  createdAt: text("created_at").notNull().default(new Date().toISOString()),
});

export type Webinar = typeof webinars.$inferSelect;
export type NewWebinar = typeof webinars.$inferInsert;
export type Registration = typeof registrations.$inferSelect;
export type NewRegistration = typeof registrations.$inferInsert;
