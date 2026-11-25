import type { Metadata } from "next";
import {
  campaignDays,
  campaignSlug,
  campaignIndexTitle,
  campaignIndexDescription,
  baseUrl,
  offerPrice,
  offerInstallments,
  contactPhone,
  contactEmail,
} from "./data";
import Link from "next/link";

export const metadata: Metadata = {
  title: campaignIndexTitle,
  description: campaignIndexDescription,
  alternates: {
    canonical: `${baseUrl}/campagnes/${campaignSlug}`,
  },
  openGraph: {
    type: "website",
    locale: "fr_FR",
    url: `${baseUrl}/campagnes/${campaignSlug}`,
    siteName: "Cap Entreprendre France",
    title: campaignIndexTitle,
    description: campaignIndexDescription,
    images: [{ url: "/og-image.png", width: 1200, height: 630, alt: "Cap Entreprendre France" }],
  },
  twitter: {
    card: "summary_large_image",
    title: campaignIndexTitle,
    description: campaignIndexDescription,
    images: ["/og-image.png"],
  },
  robots: { index: true, follow: true },
};

const localBusinessJsonLd = {
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  name: "Cap Entreprendre France",
  url: baseUrl,
  logo: `${baseUrl}/logo.png`,
  image: `${baseUrl}/og-image.png`,
  description:
    "Agence de communication et studio graphique à Grasse. Accompagnement des entrepreneurs dans leur digitalisation.",
  address: {
    "@type": "PostalAddress",
    streetAddress: "3 chemin des Capucins",
    addressLocality: "Grasse",
    postalCode: "06130",
    addressCountry: "FR",
  },
  areaServed: { "@type": "City", name: "Grasse" },
  sameAs: ["https://www.linkedin.com/company/cap-entreprendre-france"],
};

export default function CampaignIndexPage() {
  return (
    <main className="min-h-screen bg-white">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(localBusinessJsonLd) }}
      />
      <div className="mx-auto max-w-3xl px-6 py-16">
        <nav className="mb-8 text-sm text-gray-500">
          <Link href="/" className="hover:text-gray-900">Accueil</Link>
          {" > "}
          <span>Campagnes</span>
          {" > "}
          <span className="text-gray-900">Digitalisation en 7 jours</span>
        </nav>

        <h1 className="text-4xl font-bold text-gray-900 mb-4">Digitalisation en 7 jours</h1>
        <p className="text-lg text-gray-600 mb-6">
          Site web sur-mesure + fiche Google Business optimisée. Pour artisans et TPE
          à Grasse et en PACA. Tu restes propriétaire de tout.
        </p>

        <OfferBox />

        <h2 className="text-2xl font-bold text-gray-900 mt-12 mb-6">Les 7 jours, étape par étape</h2>

        <div className="space-y-6">
          {campaignDays.map((day) => (
            <article
              key={day.slug}
              className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow"
            >
              <h2 className="text-xl font-semibold text-gray-900 mb-2">
                {day.title}
              </h2>
              <p className="text-gray-600 mb-4">{day.summary}</p>
              <Link
                href={`/campagnes/${campaignSlug}/${day.slug}`}
                className="text-blue-600 hover:text-blue-800 font-medium"
              >
                Lire le détail →
              </Link>
            </article>
          ))}
        </div>

        <div className="mt-12">
          <OfferBox />
        </div>
      </div>
    </main>
  );
}

function OfferBox() {
  return (
    <section className="rounded-lg border border-gray-200 bg-gray-50 p-6">
      <p className="text-3xl font-bold text-gray-900">{offerPrice}</p>
      <p className="text-gray-600 mb-4">{offerInstallments} · paiement unique, pas d'abonnement</p>
      <ul className="text-gray-700 mb-6 space-y-1">
        <li>✓ Site professionnel jusqu'à 5 pages, adapté au mobile</li>
        <li>✓ Fiche Google Business créée ou optimisée</li>
        <li>✓ Nom de domaine et hébergement la première année</li>
        <li>✓ Garantie 7 jours : en retard de notre fait, on te rembourse 20 %</li>
      </ul>
      <div className="flex flex-wrap gap-3">
        <Link
          href="/contact-entreprise"
          className="rounded-md bg-gray-900 px-5 py-3 font-medium text-white hover:bg-gray-700"
        >
          Réserver un appel de 15 min
        </Link>
        <a
          href={`tel:+33${contactPhone.replace(/\s/g, "").slice(1)}`}
          className="rounded-md border border-gray-300 px-5 py-3 font-medium text-gray-900 hover:bg-white"
        >
          Appeler le {contactPhone}
        </a>
      </div>
      <p className="mt-3 text-sm text-gray-500">Ou écris à {contactEmail}</p>
    </section>
  );
}