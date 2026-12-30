from services import search_faqs

results = search_faqs("How can I find out when my package will arrive?")

for faq in results:
    print("\nFAQ ID:", faq["id"])
    print("Question:", faq["question"])
    print("Category:", faq["category"])
    print("Intent:", faq["intent"])
    print("Similarity:", round(faq["similarity"], 4))
    print("Answer:", faq["response"])
