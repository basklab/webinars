import { WebinarForm } from "@/components/WebinarForm";

export default function NewWebinarPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 mb-6">
        Создание вебинара
      </h1>
      <div className="bg-white rounded-xl shadow-sm p-6">
        <WebinarForm />
      </div>
    </div>
  );
}
