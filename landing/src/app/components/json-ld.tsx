export function JsonLd() {
  const structuredData = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: "VoiceForge",
    applicationCategory: "MultimediaApplication",
    operatingSystem: "Web",
    description:
      "Enterprise-grade Speech-to-Text, Text-to-Speech, and Multimodal Emotion Recognition with Hugging Face Space deployment.",
    offers: {
      "@type": "Offer",
      price: "0",
      priceCurrency: "USD",
    },
    aggregateRating: {
      "@type": "AggregateRating",
      ratingValue: "5",
      ratingCount: "209",
    },
  };

  return (
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }}
    />
  );
}
