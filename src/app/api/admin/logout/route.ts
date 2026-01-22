import { NextResponse } from "next/server";
import { clearAuthentication } from "@/lib/auth";

export async function POST() {
  await clearAuthentication();

  return NextResponse.redirect(new URL("/admin/login", process.env.NEXT_PUBLIC_BASE_URL || "http://localhost:3000"));
}
