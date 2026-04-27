"""
Amenify FAQ knowledge base.

Each entry has:
  - question : canonical question text
  - answer   : authoritative answer
  - keywords : list of terms used for lightweight keyword matching (fallback)

The knowledge base is intentionally kept small and focused so the LLM
cannot drift into topics that are not covered here.
"""

FAQ: list[dict] = [
    {
        "question": "What is Amenify?",
        "answer": (
            "Amenify is a resident-experience platform that connects apartment "
            "communities with curated home-services — including cleaning, pet care, "
            "fitness, and more — delivered directly to residents' doors."
        ),
        "keywords": ["amenify", "what", "platform", "company", "about"],
    },
    {
        "question": "How do I sign up for Amenify?",
        "answer": (
            "You can sign up through the Amenify app (iOS / Android) or at "
            "amenify.com. Use the invite code provided by your property manager "
            "to unlock community-specific perks."
        ),
        "keywords": ["sign up", "register", "create account", "join", "start"],
    },
    {
        "question": "What services does Amenify offer?",
        "answer": (
            "Amenify offers home cleaning, laundry & dry cleaning, pet sitting & "
            "dog walking, personal training, grocery delivery, handyman services, "
            "and more. Available services vary by property."
        ),
        "keywords": ["services", "offer", "available", "cleaning", "pet", "fitness", "laundry"],
    },
    {
        "question": "How do I book a service?",
        "answer": (
            "Open the Amenify app, browse available services for your community, "
            "select a provider, choose a date and time, and confirm your booking. "
            "You will receive a confirmation email and in-app notification."
        ),
        "keywords": ["book", "schedule", "appointment", "reserve", "order"],
    },
    {
        "question": "How do I cancel or reschedule a booking?",
        "answer": (
            "Go to 'My Bookings' in the app, select the booking you want to change, "
            "and tap 'Cancel' or 'Reschedule'. Cancellations made less than 24 hours "
            "before the appointment may incur a cancellation fee per the provider's policy."
        ),
        "keywords": ["cancel", "reschedule", "change", "modify", "booking"],
    },
    {
        "question": "What is the refund policy?",
        "answer": (
            "Refunds are evaluated on a case-by-case basis. If a service was not "
            "completed or you experienced a quality issue, contact support within "
            "48 hours of the appointment and we will work with the provider to "
            "issue a full or partial refund."
        ),
        "keywords": ["refund", "money back", "charge", "payment", "dispute"],
    },
    {
        "question": "How do I contact Amenify support?",
        "answer": (
            "You can reach our support team via the in-app chat, by emailing "
            "support@amenify.com, or by calling 1-800-AMENIFY (Mon–Fri, 9 AM–6 PM ET)."
        ),
        "keywords": ["contact", "support", "help", "email", "phone", "reach"],
    },
    {
        "question": "Is Amenify available at my property?",
        "answer": (
            "Amenify partners with hundreds of apartment communities across the US. "
            "Enter your zip code or property name on amenify.com/find to check "
            "availability at your address."
        ),
        "keywords": ["available", "property", "location", "zip", "address", "community"],
    },
    {
        "question": "How does pricing work?",
        "answer": (
            "Pricing is set by individual service providers and displayed transparently "
            "before you confirm a booking. Some properties subsidize services as a "
            "resident benefit — check your community page for any discounts."
        ),
        "keywords": ["price", "cost", "fee", "how much", "pricing", "discount", "subsidy"],
    },
    {
        "question": "How do I update my payment method?",
        "answer": (
            "Go to Account → Payment Methods in the app. You can add, remove, or set "
            "a default credit/debit card or link a digital wallet (Apple Pay / Google Pay)."
        ),
        "keywords": ["payment", "card", "billing", "update", "credit", "debit", "wallet"],
    },
    {
        "question": "Are Amenify service providers background-checked?",
        "answer": (
            "Yes. All service providers on the Amenify platform undergo a thorough "
            "background check before they are approved to serve residents. We also "
            "collect and display verified reviews."
        ),
        "keywords": ["background check", "safe", "trust", "verified", "provider", "security"],
    },
    {
        "question": "How do I leave a review for a provider?",
        "answer": (
            "After a completed booking you will receive a prompt in the app and via "
            "email to rate your experience. You can also navigate to 'My Bookings', "
            "select the completed service, and tap 'Leave a Review'."
        ),
        "keywords": ["review", "rating", "feedback", "rate", "stars"],
    },
]


def build_faq_context() -> str:
    """Return the FAQ formatted as a numbered list for the system prompt."""
    lines = ["Amenify FAQ Knowledge Base", "=" * 40]
    for i, entry in enumerate(FAQ, start=1):
        lines.append(f"\nQ{i}: {entry['question']}")
        lines.append(f"A{i}: {entry['answer']}")
    return "\n".join(lines)
