export function StatusPage() {
  return (
    <main className="w-full max-w-md rounded-xl border border-[#2a3542] bg-[#1a222c] p-8">
      <h1 className="mb-1 text-[1.35rem] leading-tight">Face API</h1>
      <p className="mb-4 font-semibold text-[#3dd68c]">API no ar</p>
      <p className="mb-4 leading-snug text-[#9aa7b5]">Identificação facial por API key.</p>
      <p>
        <a className="text-[#6cb6ff]" href="/docs">
          Documentação
        </a>
        <span className="text-[#9aa7b5]"> · </span>
        <a className="text-[#6cb6ff]" href="/api/v1/health">
          Health
        </a>
      </p>
    </main>
  )
}
