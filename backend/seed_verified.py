# Adds the researched ingredients to the verifiedingredient table in Supabase.
from sqlmodel import Session, select
from database import VerifiedIngredient, create_db, engine

BSF = "https://www.britishskinfoundation.org.uk/resources/which-pharmaceutical-skincare-you-shouldnt-mix-and-why"
TRETINOIN_LABEL = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4af7484c-53e8-4ccb-a387-f20efb7a0bea"
NOT_FOUND = "No source found yet"

INGREDIENTS = [
    {
        "name": "Retinol",
        "inci_name": "Retinol",
        "function": "Skin conditioning. Often used for uneven tone, acne, texture and anti-aging.",
        "safety_finding": "CIR expert panel: safe at the amounts used in cosmetics (1987, looked at again in 2005). EU limit: 0.3%, or 0.05% in body lotion.",
        "avoid_with": "Benzoyl peroxide, AHAs (like glycolic acid), or vitamin C in the same routine.",
        "caution": "Be careful with dry skin, skin allergies, or a lot of redness. If pregnant, trying to get pregnant, or breastfeeding, ask a doctor first.",
        "sources": [
            "https://cosmileeurope.eu/inci/detail/13645/retinol/",
            "https://library.scconline.org/v060n05/12",
            "https://www.exponent.com/article/navigating-new-annex-iii-restrictions-vitamin-cosmetics",
            BSF,
            "https://www.aad.org/public/everyday-care/skin-care-secrets/anti-aging/retinoid-retinol",
            "https://www.upmc.com/healthbeat/skin-care/retinol-benefits",
        ],
    },
    {
        "name": "Niacinamide",
        "inci_name": "Niacinamide",
        "function": "In skincare, niacinamide (vitamin B3) functions as a multi-tasking barrier builder, oil regulator, and anti-inflammatory agent that improves uneven tone, redness, and fine lines without harsh exfoliation.",
        "safety_finding": "CIR expert panel: safe as used in cosmetics.",
        "avoid_with": NOT_FOUND,
        "caution": "Sensitive skin should start with a low amount. Rarely, it can cause itching, mild burning, redness, or an allergic reaction.",
        "sources": [
            "https://journals.sagepub.com/doi/10.1080/10915810500434183",
            "https://pubmed.ncbi.nlm.nih.gov/16596767/",
            "https://health.clevelandclinic.org/niacinamide",
        ],
    },
    {
        "name": "Vitamin C",
        "inci_name": "Ascorbic Acid",
        "function": "Primarily as a potent antioxidant that defends against UV damage, stimulates collagen production, and fades dark spots.",
        "safety_finding": "Cleveland Clinic: most people have no problems with it. No CIR finding found yet.",
        "avoid_with": "Retinol in the same routine. Use vitamin C in the morning and retinol at night.",
        "caution": "Can cause mild irritation, redness, or dryness. Stop and get help for a rash, hives, or swelling.",
        "sources": [
            "https://health.clevelandclinic.org/vitamin-c-serum",
            BSF,
            "https://my.clevelandclinic.org/health/drugs/vitamin-c-topical-solution",
        ],
    },
    {
        "name": "Salicylic Acid",
        "inci_name": "Salicylic Acid",
        "function": "Helps break down and loosen dead skin. Used for acne.",
        "safety_finding": "Sold as an acne medicine, follow the label. No CIR finding found yet.",
        "avoid_with": "Tretinoin, unless a doctor says so. Also other acne treatments like benzoyl peroxide, unless a doctor or pharmacist says it's okay.",
        "caution": "Don't use on broken, red, swollen, irritated, or infected skin, or on large areas of the body. Skin may get dry or irritated at first. Not recommended for children under 2.",
        "sources": [
            "https://medlineplus.gov/druginfo/meds/a607072.html",
            "https://www.mayoclinic.org/drugs-supplements/salicylic-acid-topical-route/precautions/drg-20066030",
            TRETINOIN_LABEL,
            "https://www.nhs.uk/medicines/benzoyl-peroxide/common-questions-about-benzoyl-peroxide/",
        ],
    },
    {
        "name": "Glycolic Acid",
        "inci_name": "Glycolic Acid",
        "function": "Exfoliant (an AHA).",
        "safety_finding": "CIR expert panel: no more than 10%, at a pH of 3.5 or higher.",
        "avoid_with": "Retinol, tretinoin, or other retinoids.",
        "caution": "Can make skin burn more easily in the sun while using it and for up to a week after stopping. Wear sunscreen.",
        "sources": [
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC3362829",
            BSF,
            "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/guidance-industry-labeling-cosmetics-containing-alpha-hydroxy-acids",
        ],
    },
    {
        "name": "Hyaluronic Acid",
        "inci_name": "Hyaluronic Acid",
        "function": "Holds water, which helps skin stay hydrated.",
        "safety_finding": "Cleveland Clinic: safe, reactions are rare, and it's safe if pregnant or nursing.",
        "avoid_with": NOT_FOUND,
        "caution": "Harvard: side effects are unlikely when it's used on skin.",
        "sources": [
            "https://my.clevelandclinic.org/health/articles/22915-hyaluronic-acid",
            "https://www.health.harvard.edu/staying-healthy/hyaluronic-acid-for-skin-benefits-how-to-use-it-and-side-effects",
        ],
    },
    {
        "name": "Benzoyl Peroxide",
        "inci_name": "Benzoyl Peroxide",
        "function": "Acne medicine.",
        "safety_finding": "NHS: most adults, and children 12 and older, can use it. Can be used during pregnancy.",
        "avoid_with": "Retinol in the same routine (benzoyl peroxide in the morning, retinol at night). Other acne treatments, unless a doctor or pharmacist says it's okay.",
        "caution": "Can bleach hair, clothes, and towels. Don't use on skin that's cut, broken, sunburned, or has eczema. Use sun protection.",
        "sources": [
            "https://www.nhs.uk/medicines/benzoyl-peroxide/who-can-and-cannot-use-benzoyl-peroxide",
            "https://www.nhs.uk/medicines/benzoyl-peroxide/pregnancy-breastfeeding-and-fertility-while-using-benzoyl-peroxide",
            "https://www.nhs.uk/medicines/benzoyl-peroxide/",
            BSF,
            "https://www.webmd.com/drugs/2/drug-61165/benzac-w-5-topical/details/list-conditions",
        ],
    },
    {
        "name": "Ceramides",
        "inci_name": "Several, such as Ceramide NP",
        "function": "Skin conditioning. Fats that lock in moisture and help protect the skin barrier.",
        "safety_finding": "CIR expert panel: safe as used in cosmetics.",
        "avoid_with": NOT_FOUND,
        "caution": "Try a small patch first. Stop if there's redness, itching, or irritation.",
        "sources": [
            "https://health.clevelandclinic.org/ceramides",
            "https://pure.psu.edu/en/publications/safety-assessment-of-ceramides-as-used-in-cosmetics/",
            "https://ro.co/dermatology/ceramides-for-skin/",
        ],
    },
    {
        "name": "Azelaic Acid",
        "inci_name": "Azelaic Acid",
        "function": "Treats acne and rosacea. Also helps fade dark marks.",
        "safety_finding": "Used as a medicine, often by prescription. Follow the label. No CIR finding found yet.",
        "avoid_with": NOT_FOUND,
        "caution": "Can cause burning, stinging, itching, redness, or dryness, and can lighten skin color. Don't use if allergic to it or to anything else in the product.",
        "sources": [
            "https://dermnetnz.org/topics/azelaic-acid",
            "https://www.webmd.com/drugs/2/drug-12106-7039/azelaic-acid-cream/details",
            "https://www.webmd.com/drugs/2/drug-12106-1719/azelaic-acid-foam/details",
        ],
    },
    {
        "name": "Tretinoin",
        "inci_name": "None (prescription medicine)",
        "function": "Prescription retinoid for acne.",
        "safety_finding": "Only with a prescription. Follow the doctor's directions.",
        "avoid_with": "Glycolic acid and other AHAs. Be careful with salicylic acid, sulfur, or resorcinol. Ask the doctor before using it with benzoyl peroxide.",
        "caution": "Don't use on sunburned, cut, or eczema skin. Skin burns more easily in the sun. If pregnant or trying to get pregnant, talk to the doctor first.",
        "sources": [
            TRETINOIN_LABEL,
            "https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/020475s029lbl.pdf",
            "https://healthy.kaiserpermanente.org/health-wellness/drug-encyclopedia/drug.retin-a-0-05-topical-cream.161476",
            BSF,
            "https://myhealth.alberta.ca/Health/medications/pages/conditions.aspx?Hwid=fdb5039",
        ],
    },
]


def save_verified():
    added = updated = skipped = 0
    with Session(engine) as session:
        for item in INGREDIENTS:
            data = {key: value for key, value in item.items() if key != "sources"}
            data["source_urls"] = "\n".join(item["sources"])

            row = session.exec(
                select(VerifiedIngredient).where(VerifiedIngredient.name == item["name"])
            ).first()

            if row is None:
                session.add(VerifiedIngredient(**data))
                added += 1
            elif row.verified:
                skipped += 1
            else:
                for key, value in data.items():
                    setattr(row, key, value)
                session.add(row)
                updated += 1
        session.commit()
    print(f"Added {added}, updated {updated}, skipped {skipped} already verified")


if __name__ == "__main__":
    create_db()  # makes the new table if it isn't there yet
    save_verified()
