import Link from "next/link";

/**
 * 공개 홈. 아직 소개 페이지가 없어 비워두고 어드민 입구만 둔다.
 * (대시보드는 /admin — 미들웨어가 세션 쿠키로 막는다)
 */
export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-4 px-6 text-center">
      <h1 className="text-2xl font-semibold tracking-tight">WithGod</h1>
      <p className="text-sm text-zinc-500 dark:text-zinc-400">
        매일의 말씀을 전하는 앱
      </p>
      {/* 로그인 전에 미리 받으면 「로그인 화면으로 리다이렉트」가 라우터 캐시에
          남는다 — 어드민은 매번 미들웨어를 새로 거치게 미리 받지 않는다. */}
      <Link
        href="/admin"
        prefetch={false}
        className="mt-2 text-sm text-zinc-500 underline underline-offset-4 dark:text-zinc-400"
      >
        어드민
      </Link>
    </main>
  );
}
