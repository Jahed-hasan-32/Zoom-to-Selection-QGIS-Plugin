# Quick Zoom (QGIS Plugin v1.1.0)

**Quick Zoom** is a universal QGIS vector navigation and attribute-editing plugin (compatible with **QGIS 3.16 – 3.40+** on both **PyQt5 & PyQt6**) that zooms smoothly to features at a fixed **1:128** scale, highlights **only** the active feature on the map canvas, and provides a fast, non-modal attribute table editor.

## ✨ What's New in v1.1.0
- **Show Selected Features / Show All Features Switcher:** Bottom-left dropdown button (QGIS Attribute Table style) to toggle seamlessly between viewing only selected features or all features in the active layer.
- **Search Match Counter & Auto-Selection:** Searching by any chosen attribute field displays a live match badge (`Matched: X features`), automatically selects all matching features on the map, and loads them together in **Show Selected Features** mode.

## 🚀 Key Features
- **1:128 Precision Zoom & Single-Feature Highlight:** Automatically centers and zooms to the active feature at `1:128` scale while flashing and highlighting only that active feature.
- **Field Search & Filtering:** Select any field using `QgsFieldComboBox` and search by exact or partial text/numeric values.
- **QGIS Attribute Form Dropdown Support:** Edits cells directly using your layer's configured QGIS Attribute Form widgets (`ValueMap`, `ValueRelation`, `Classification`, `CheckBox`).
- **Inline Edit & Save Controls:** Toggle layer edit mode (`Editing: ON / OFF`) and commit changes (`Save Edits`) directly from the Quick Zoom window.
- **Layer Visibility & Bring to Top:** Automatically ensures the target layer is visible and includes a **Bring to Top** button to move the active layer to the top of the Layers panel.
- **Column Management & Sorting:** Show, hide, or drag-reorder columns via **Organize Columns...** (saved per layer), and sort ascending/descending from the column header context menu.
- **Keyboard & Mouse Navigation:** Navigate features effortlessly with `Previous Zoom (↑ / ←)`, `Zoom (Enter)`, `Next Zoom (↓ / →)`, or table row clicks.

## 📦 Installation
1. Download `Quick_Zoom_QGIS_Plugin_v1.1.0.zip` from the [Releases](https://github.com/Jahed-hasan-32/Zoom-to-Selection-QGIS-Plugin/releases) page (or zip the `Quick_Zoom` folder).
2. Open **QGIS** → **Plugins** → **Manage and Install Plugins...** → **Install from ZIP**.
3. Select the ZIP file and click **Install Plugin**.

## 📁 Repository Structure
```text
Quick_Zoom/
├── __init__.py
├── icon.png
├── metadata.txt
└── zoom_to_selection.py
README.md
```

## 👤 Author
- **MD Jahed Hasan**  
- GitHub: [@Jahed-hasan-32](https://github.com/Jahed-hasan-32)
