export type CampaignDay = {
  slug: string;
  dayNumber: number;
  title: string;
  titleTag: string;
  summary: string;
  description: string;
  content: string;
  datePublished: string;
  ogImage: string;
};

export const campaignSlug = "digitalisation-en-7-jours";
export const campaignTitle = "Digitalisation en 7 jours";
export const campaignIndexTitle =
  "Digitalisation en 7 jours — Site web + fiche Google | Cap Entreprendre France";
export const campaignIndexDescription =
  "Digitalisation en 7 jours : site web sur-mesure + fiche Google Business optimisée. Pour artisans et TPE à Grasse et en PACA. 999 €, payable en 3 fois, mise en ligne garantie en 7 jours.";
export const baseUrl = "https://cap-entreprendre-france.fr";
export const offerPrice = "999 €";
export const offerInstallments = "ou 3 × 333 € sans frais";
export const contactPhone = "07 80 85 85 58";
export const contactEmail = "contact@cap-entreprendre-france.fr";

export const campaignDays: CampaignDay[] = [
  {
    slug: "jour-1-echange-et-decouverte",
    dayNumber: 1,
    title: "Jour 1 : Échange et découverte",
    titleTag: "Jour 1 : Échange et découverte | Cap Entreprendre France",
    summary:
      "Échange de 30 min pour comprendre ton métier, tes services et tes clients cibles",
    description:
      "Jour 1 : on échange 30 min sur ton métier, tes services et tes clients cibles. Digitalisation en 7 jours par Cap Entreprendre France, agence à Grasse.",
    content:
      "On commence par un échange de 30 minutes. L'objectif : comprendre ton métier, tes services, tes clients cibles et ce qui te différencie. Pas de jargon, pas de questionnaire interminable. Juste une conversation pour qu'on sache exactement ce dont tu as besoin. Tu n'as pas besoin de comprendre le web. On s'en occupe.",
    datePublished: "2026-09-14T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-2-redaction-du-contenu",
    dayNumber: 2,
    title: "Jour 2 : Rédaction du contenu",
    titleTag: "Jour 2 : Rédaction du contenu | Cap Entreprendre France",
    summary:
      "Rédaction du contenu du site et préparation de la fiche Google Business",
    description:
      "Jour 2 : rédaction du contenu de ton site et préparation de la fiche Google. Digitalisation en 7 jours par Cap Entreprendre France, agence à Grasse.",
    content:
      "On rédige le contenu de ton site : tes services, ton histoire, tes zones d'intervention. On prépare aussi le contenu de ta fiche Google Business : description, horaires, photos. Tout est pensé pour ton métier, pas un template générique. Tu valides, on ajuste.",
    datePublished: "2026-09-15T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-3-design-et-mise-en-page",
    dayNumber: 3,
    title: "Jour 3 : Design et mise en page",
    titleTag: "Jour 3 : Design et mise en page | Cap Entreprendre France",
    summary:
      "Design et mise en page du site, sur-mesure et pensé pour ton métier",
    description:
      "Jour 3 : design et mise en page du site sur-mesure, pensé pour ton métier. Digitalisation en 7 jours par Cap Entreprendre France, agence à Grasse.",
    content:
      "On passe au design. Ton site prend forme visuellement : couleurs, typographie, mise en page. Pas un template vite fait : un site qui reflète ton savoir-faire. On construit une identité visuelle qui te ressemble et qui parle à tes clients.",
    datePublished: "2026-09-16T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-4-integration-photos-et-contenus",
    dayNumber: 4,
    title: "Jour 4 : Intégration des photos et contenus",
    titleTag: "Jour 4 : Photos et contenus | Cap Entreprendre France",
    summary: "Intégration des photos et contenus sur le site",
    description:
      "Jour 4 : intégration des photos et contenus sur ton site sur-mesure. Digitalisation en 7 jours par Cap Entreprendre France, agence à Grasse.",
    content:
      "On intègre tout : tes photos, tes services, tes textes, ton formulaire de contact. Chaque élément est placé pour que tes clients trouvent rapidement l'information qu'ils cherchent. Le site devient concret, vivant, prêt à recevoir tes visiteurs.",
    datePublished: "2026-09-17T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-5-fiche-google-business",
    dayNumber: 5,
    title: "Jour 5 : Création de la fiche Google Business",
    titleTag: "Jour 5 : Fiche Google Business | Cap Entreprendre France",
    summary:
      "Création et optimisation de la fiche Google Business avec photos, horaires et avis",
    description:
      "Jour 5 : création et optimisation de ta fiche Google Business avec photos, horaires et avis. Digitalisation en 7 jours par Cap Entreprendre France, Grasse.",
    content:
      "On crée ou optimise ta fiche Google Business. Photos, horaires, zone d'intervention, description de tes services, collecte d'avis clients. C'est ce qui te fait apparaître dans les recherches locales et sur Google Maps quand un client cherche ton métier près de chez lui.",
    datePublished: "2026-09-18T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-6-relecture-et-ajustements",
    dayNumber: 6,
    title: "Jour 6 : Relecture et ajustements",
    titleTag: "Jour 6 : Relecture et ajustements | Cap Entreprendre France",
    summary:
      "Relecture et ajustements avec le client pour un site parfait",
    description:
      "Jour 6 : relecture et ajustements avec toi, pour un site parfait avant la mise en ligne. Digitalisation en 7 jours par Cap Entreprendre France, Grasse.",
    content:
      "On parcourt le site ensemble. Tu regardes, tu commentes, on ajuste. C'est le moment des derniers détails : un texte à reformuler, une photo à repositionner, une information à ajouter. On s'assure que le site est exactement comme tu le veux avant la mise en ligne.",
    datePublished: "2026-09-19T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
  {
    slug: "jour-7-mise-en-ligne",
    dayNumber: 7,
    title: "Jour 7 : Mise en ligne et activation",
    titleTag: "Jour 7 : Mise en ligne du site | Cap Entreprendre France",
    summary:
      "Mise en ligne du site et activation de la fiche Google Business",
    description:
      "Jour 7 : mise en ligne du site et activation de la fiche Google. Tu es en ligne, tes clients te trouvent. Digitalisation en 7 jours par Cap Entreprendre France.",
    content:
      "Le grand jour. On met ton site en ligne et on active ta fiche Google Business. Tes clients peuvent enfin te trouver en ligne. En 7 jours, tu passes d'invisible à trouvé. On s'est occupé de tout. Tu te concentres sur ton métier.",
    datePublished: "2026-09-20T08:00:00+02:00",
    ogImage: "/og-image.png",
  },
];

export function getDayBySlug(slug: string): CampaignDay | undefined {
  return campaignDays.find((day) => day.slug === slug);
}