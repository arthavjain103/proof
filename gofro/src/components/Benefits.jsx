import TextEmerge from "./TextEmerge.jsx";

const benefits = [
  {
    title: "Verified emails",
    desc: "Confidence labels for every address. Catch-all detection, MX records, and SMTP checks without sending.",
  },
  {
    title: "Real connections",
    desc: "Same school, past company, or skill match — every suggestion comes from checkable facts.",
  },
  {
    title: "No spam",
    desc: "Limited to 250 drafts per week. This is for thoughtful outreach, not mass mailing.",
  },
  {
    title: "Respect first",
    desc: "We check robots.txt, honor rate limits, and never scrape sites that say no.",
  },
  {
    title: "Transparent AI",
    desc: "See exactly what data we used. Every fact has a source. No hallucinations.",
  },
  {
    title: "Full control",
    desc: "Review every draft and email before anything is sent. You're always in charge.",
  },
];

export default function Benefits() {
  return (
    <section
      id="benefits"
      className="mx-auto max-w-5xl scroll-mt-28 px-4 pt-20 sm:px-6"
    >
      <div className="text-center">
        <p className="text-[12px] font-bold tracking-widest text-zinc-400 uppercase">
          Benefits
        </p>
        <h2 className="mt-3">
          <TextEmerge
            text="Cold outreach you stop worrying about"
            tag="p"
            color="#ffffff"
            font={{
              fontFamily: "Inter",
              fontWeight: 700,
              fontSize: "36px",
              letterSpacing: "-0.02em",
              lineHeight: "1.15em",
              textAlign: "center",
            }}
            staggerFrom="center"
            transition={{
              duration: 0.5,
              delay: 0,
              ease: "easeOut",
              staggerChildren: 0.04,
            }}
          />
        </h2>
      </div>
      <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {benefits.map((b) => (
          <div
            key={b.title}
            className="rounded-3xl border border-white/10 bg-white/[0.04] p-6"
          >
            <h3 className="text-[16px] font-bold text-white">{b.title}</h3>
            <p className="mt-1.5 text-[14px] leading-relaxed text-zinc-400">
              {b.desc}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}
