import pytest

from app.services.knowledge_base import KnowledgeBase


def test_pho_values(kb):
    info = kb.info("pho")
    assert info["name_vi"] == "Phở"
    assert info["name_en"] == "Beef noodle soup"
    assert info["kcal_100g"] == 83
    assert info["protein_100g"] == 5.0
    assert info["serving_g"] == 600
    assert info["verified"] is True


def test_verified_slugs_match_the_model(kb):
    model_classes = {
        "com_tam",
        "com_ga",
        "pho",
        "mi_quang",
        "banh_xeo",
        "cola",
        "fanta",
        "matcha_latte",
        "bia",
    }
    assert model_classes <= kb.verified_slugs


def test_unverified_row_is_not_usable(kb):
    assert kb.info("banh_mi") is None


def test_missing_macros_are_not_usable(tmp_path):
    csv_path = tmp_path / "foods.csv"
    csv_path.write_text(
        "id,slug,name_vi,name_en,group,kcal_100g,protein_100g,carb_100g,fat_100g,"
        "serving_g,density_g_ml,verified\n"
        "0,pho,Phở,Beef noodle soup,dish,,,,,550,1.0,True\n",
        encoding="utf-8-sig",
    )
    assert KnowledgeBase(csv_path).info("pho") is None


def test_duplicate_slug_fails(tmp_path):
    csv_path = tmp_path / "foods.csv"
    csv_path.write_text(
        "id,slug,name_vi,name_en,group,kcal_100g,protein_100g,carb_100g,fat_100g,"
        "serving_g,density_g_ml,verified\n"
        "0,pho,Phở,Beef noodle soup,dish,70,4.5,9,1.8,550,1.0,True\n"
        "1,pho,Phở,Beef noodle soup,dish,70,4.5,9,1.8,550,1.0,True\n",
        encoding="utf-8-sig",
    )
    with pytest.raises(ValueError, match="duplicate slug"):
        KnowledgeBase(csv_path)


def test_bad_macro_fails_at_load(tmp_path):
    csv_path = tmp_path / "foods.csv"
    csv_path.write_text(
        "id,slug,name_vi,name_en,group,kcal_100g,protein_100g,carb_100g,fat_100g,"
        "serving_g,density_g_ml,verified\n"
        "0,pho,Phở,Beef noodle soup,dish,abc,4.5,9,1.8,550,1.0,True\n",
        encoding="utf-8-sig",
    )
    with pytest.raises(ValueError, match="pho"):
        KnowledgeBase(csv_path)
