import os

from qgis.PyQt.QtCore import Qt, QVariant
from qgis.PyQt.QtGui import QIcon, QKeySequence
from qgis.PyQt.QtWidgets import (
    QAction, QMessageBox, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QStyledItemDelegate,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMenu, QListWidget, QListWidgetItem, QDialogButtonBox, QToolButton, QFrame
)

# PyQt5 / PyQt6 cross-compatible QShortcut import
try:
    from qgis.PyQt.QtWidgets import QShortcut
except ImportError:
    from qgis.PyQt.QtGui import QShortcut

from qgis.core import (
    Qgis, QgsProject, QgsVectorLayer, QgsWkbTypes,
    QgsCoordinateTransform, QgsFeatureRequest, QgsSettings
)
from qgis.gui import QgsFieldComboBox

PLUGIN_DIR = os.path.dirname(__file__)
ZOOM_SCALE = 128  # fixed map scale (1:128)
VERSION = "1.1.0"
AUTHOR = "MD Jahed Hasan"
PLUGIN_TITLE = "Quick Zoom"

# --- PyQt5 & PyQt6 Cross-Version Enum Compatibility Helpers ---
ITEM_FLAG_CHECKABLE = getattr(Qt, "ItemIsUserCheckable", None) or Qt.ItemFlag.ItemIsUserCheckable
ITEM_FLAG_DRAG = getattr(Qt, "ItemIsDragEnabled", None) or Qt.ItemFlag.ItemIsDragEnabled
ITEM_FLAG_ENABLED = getattr(Qt, "ItemIsEnabled", None) or Qt.ItemFlag.ItemIsEnabled
ITEM_FLAG_SELECTABLE = getattr(Qt, "ItemIsSelectable", None) or Qt.ItemFlag.ItemIsSelectable

CHECK_STATE_CHECKED = getattr(Qt, "Checked", None) or Qt.CheckState.Checked
CHECK_STATE_UNCHECKED = getattr(Qt, "Unchecked", None) or Qt.CheckState.Unchecked

WINDOW_NON_MODAL = getattr(Qt, "NonModal", None) or Qt.WindowModality.NonModal
FOCUS_NO_FOCUS = getattr(Qt, "NoFocus", None) or Qt.FocusPolicy.NoFocus
MENU_BUTTON_POPUP = (
    getattr(QToolButton, "MenuButtonPopup", None)
    or QToolButton.ToolButtonPopupMode.MenuButtonPopup
)
TOOL_TEXT_BESIDE_ICON = (
    getattr(Qt, "ToolButtonTextBesideIcon", None)
    or Qt.ToolButtonStyle.ToolButtonTextBesideIcon
)
CONTEXT_CUSTOM_MENU = getattr(Qt, "CustomContextMenu", None) or Qt.ContextMenuPolicy.CustomContextMenu
USER_ROLE = getattr(Qt, "UserRole", None) or Qt.ItemDataRole.UserRole
EDIT_ROLE = getattr(Qt, "EditRole", None) or Qt.ItemDataRole.EditRole
DISPLAY_ROLE = getattr(Qt, "DisplayRole", None) or Qt.ItemDataRole.DisplayRole
FOREGROUND_ROLE = getattr(Qt, "ForegroundRole", None) or Qt.ItemDataRole.ForegroundRole
GRAY_COLOR = getattr(Qt, "gray", None) or Qt.GlobalColor.gray

KEY_UP = getattr(Qt, "Key_Up", None) or Qt.Key.Key_Up
KEY_DOWN = getattr(Qt, "Key_Down", None) or Qt.Key.Key_Down
KEY_LEFT = getattr(Qt, "Key_Left", None) or Qt.Key.Key_Left
KEY_RIGHT = getattr(Qt, "Key_Right", None) or Qt.Key.Key_Right
SHORTCUT_WIDGET_CHILDREN = (
    getattr(Qt, "WidgetWithChildrenShortcut", None)
    or Qt.ShortcutContext.WidgetWithChildrenShortcut
)

DRAG_INTERNAL_MOVE = (
    getattr(QAbstractItemView, "InternalMove", None)
    or QAbstractItemView.DragDropMode.InternalMove
)
SELECT_ROWS = (
    getattr(QAbstractItemView, "SelectRows", None)
    or QAbstractItemView.SelectionBehavior.SelectRows
)
SINGLE_SELECTION = (
    getattr(QAbstractItemView, "SingleSelection", None)
    or QAbstractItemView.SelectionMode.SingleSelection
)
NO_EDIT_TRIGGERS = (
    getattr(QAbstractItemView, "NoEditTriggers", None)
    or QAbstractItemView.EditTrigger.NoEditTriggers
)
DOUBLE_CLICKED = (
    getattr(QAbstractItemView, "DoubleClicked", None)
    or QAbstractItemView.EditTrigger.DoubleClicked
)
EDIT_KEY_PRESSED = (
    getattr(QAbstractItemView, "EditKeyPressed", None)
    or QAbstractItemView.EditTrigger.EditKeyPressed
)
SELECTED_CLICKED = (
    getattr(QAbstractItemView, "SelectedClicked", None)
    or QAbstractItemView.EditTrigger.SelectedClicked
)
EDITING_STATE = (
    getattr(QAbstractItemView, "EditingState", None)
    or QAbstractItemView.State.EditingState
)
ENSURE_VISIBLE = (
    getattr(QAbstractItemView, "EnsureVisible", None)
    or QAbstractItemView.ScrollHint.EnsureVisible
)
HEADER_INTERACTIVE = (
    getattr(QHeaderView, "Interactive", None)
    or QHeaderView.ResizeMode.Interactive
)

BTN_OK = getattr(QDialogButtonBox, "Ok", None) or QDialogButtonBox.StandardButton.Ok
BTN_CANCEL = getattr(QDialogButtonBox, "Cancel", None) or QDialogButtonBox.StandardButton.Cancel

MSG_SAVE = getattr(QMessageBox, "Save", None) or QMessageBox.StandardButton.Save
MSG_DISCARD = getattr(QMessageBox, "Discard", None) or QMessageBox.StandardButton.Discard
MSG_CANCEL = getattr(QMessageBox, "Cancel", None) or QMessageBox.StandardButton.Cancel

DIALOG_ACCEPTED = getattr(QDialog, "Accepted", None) or QDialog.DialogCode.Accepted

QGIS_INFO = getattr(Qgis, "Info", None) or Qgis.MessageLevel.Info
QGIS_WARNING = getattr(Qgis, "Warning", None) or Qgis.MessageLevel.Warning


def exec_dialog(dlg):
    """Compatible with both PyQt5 (.exec_()) and PyQt6 (.exec())."""
    try:
        if hasattr(dlg, "exec"):
            return dlg.exec()
        return dlg.exec_()
    except Exception:
        return 0


def exec_menu(menu, global_pos):
    """Compatible with both PyQt5 (.exec_()) and PyQt6 (.exec())."""
    try:
        if hasattr(menu, "exec"):
            return menu.exec(global_pos)
        return menu.exec_(global_pos)
    except Exception:
        return None


def is_null_value(val):
    """Safely check NULL across PyQt5, PyQt6, Python 3.9-3.12+, and all QGIS 3.x builds."""
    if val is None:
        return True
    try:
        if isinstance(val, QVariant) and val.isNull():
            return True
    except Exception:
        pass
    try:
        if hasattr(val, "isNull") and callable(val.isNull) and val.isNull():
            return True
    except Exception:
        pass
    return False


def is_layer_alive(layer):
    """Return True only when layer is a valid, non-deleted QgsVectorLayer."""
    if layer is None:
        return False
    try:
        return isinstance(layer, QgsVectorLayer) and layer.isValid()
    except RuntimeError:
        return False
    except Exception:
        return False


def get_field_dropdown_options(layer, field_idx):
    """
    Extract dropdown (label, stored_value) pairs from QGIS Layer Properties -> Attributes Form
    (supports ValueMap, ValueRelation, Classification, CheckBox, etc.).
    Returns list of (display_label, raw_value) if configured as a dropdown, else None.
    """
    if not is_layer_alive(layer) or field_idx < 0:
        return None
    try:
        setup = layer.editorWidgetSetup(field_idx)
        wtype = (setup.type() or "").strip()
        cfg = setup.config() or {}
    except Exception:
        return None

    options = []

    if wtype == "ValueMap":
        raw_map = cfg.get("map")
        if isinstance(raw_map, list):
            for entry in raw_map:
                if isinstance(entry, dict):
                    for desc, val in entry.items():
                        options.append((str(desc), val))
        elif isinstance(raw_map, dict):
            for desc, val in raw_map.items():
                options.append((str(desc), val))
        return options if options else None

    if wtype == "ValueRelation":
        try:
            ref_layer_id = cfg.get("Layer")
            key_col = cfg.get("Key")
            val_col = cfg.get("Value")
            allow_null = bool(cfg.get("AllowNull", False))
            order_by_val = bool(cfg.get("OrderByValue", False))
            filter_expr = (cfg.get("FilterExpression") or "").strip()

            ref_layer = QgsProject.instance().mapLayer(ref_layer_id) if ref_layer_id else None
            if is_layer_alive(ref_layer) and key_col and val_col:
                if allow_null:
                    options.append(("NULL", None))
                req = QgsFeatureRequest()
                if filter_expr:
                    req.setFilterExpression(filter_expr)
                fetched = []
                for feat in ref_layer.getFeatures(req):
                    k = feat[key_col]
                    v = feat[val_col]
                    disp = "NULL" if is_null_value(v) else str(v)
                    fetched.append((disp, None if is_null_value(k) else k))
                if order_by_val:
                    fetched.sort(key=lambda pair: pair[0].lower())
                options.extend(fetched)
                return options if options else None
        except Exception:
            return None

    if wtype == "Classification":
        try:
            renderer = layer.renderer()
            if renderer and hasattr(renderer, "categories"):
                for cat in renderer.categories():
                    val = cat.value()
                    lbl = cat.label() or ("" if is_null_value(val) else str(val))
                    options.append((str(lbl), val))
                return options if options else None
        except Exception:
            return None

    if wtype == "CheckBox":
        checked_val = cfg.get("CheckedState", True)
        unchecked_val = cfg.get("UncheckedState", False)
        options.append((f"True ({checked_val})", checked_val))
        options.append((f"False ({unchecked_val})", unchecked_val))
        return options

    return None


class AttributeFormDelegate(QStyledItemDelegate):
    """
    Table cell delegate that automatically renders a QComboBox dropdown whenever
    the active layer's field uses a QGIS Attributes Form dropdown (ValueMap, ValueRelation, etc.).
    """

    def __init__(self, layer, table, parent=None):
        super().__init__(parent)
        self.layer = layer
        self.table = table

    def _get_col_name(self, index):
        header_item = self.table.horizontalHeaderItem(index.column())
        return header_item.text() if header_item else ""

    def createEditor(self, parent, option, index):
        if is_layer_alive(self.layer):
            col_name = self._get_col_name(index)
            field_idx = self.layer.fields().indexOf(col_name)
            options = get_field_dropdown_options(self.layer, field_idx)
            if options:
                combo = QComboBox(parent)
                combo.setEditable(False)
                for disp, raw_val in options:
                    # Show "Description (code)" if different so user sees both clearly
                    if raw_val is None or str(raw_val) == "{2839923C-8B7D-419E-B84B-CA2FE9B80EC7}":
                        label = disp
                        store_val = "NULL"
                    elif disp != str(raw_val):
                        label = f"{disp}  [{raw_val}]"
                        store_val = str(raw_val)
                    else:
                        label = disp
                        store_val = str(raw_val)
                    combo.addItem(label, store_val)
                # Auto-open dropdown popup as soon as editing triggers
                try:
                    from qgis.PyQt.QtCore import QTimer
                    QTimer.singleShot(0, combo.showPopup)
                except Exception:
                    pass
                return combo
        return super().createEditor(parent, option, index)

    def setEditorData(self, editor, index):
        if isinstance(editor, QComboBox):
            current_raw = index.data(USER_ROLE + 1)
            if current_raw is None:
                current_raw = index.data(EDIT_ROLE) or ""
            current_str = str(current_raw).strip()
            for i in range(editor.count()):
                item_val = str(editor.itemData(i)).strip()
                if item_val == current_str or item_val.lower() == current_str.lower():
                    editor.setCurrentIndex(i)
                    return
            # Fallback match against visible text
            for i in range(editor.count()):
                if editor.itemText(i).lower().startswith(current_str.lower()):
                    editor.setCurrentIndex(i)
                    return
            return
        super().setEditorData(editor, index)

    def setModelData(self, editor, model, index):
        if isinstance(editor, QComboBox):
            chosen_val = editor.currentData()
            if chosen_val is None:
                chosen_val = editor.currentText()
            model.setData(index, str(chosen_val), EDIT_ROLE)
            return
        super().setModelData(editor, model, index)


class ColumnConfigDialog(QDialog):
    """QGIS Attribute Table style 'Organize Columns' dialog."""

    def __init__(self, all_columns, visible_columns, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Organize Columns")
        self.resize(340, 400)

        layout = QVBoxLayout(self)
        info = QLabel("Check columns to show and drag or use buttons to reorder:")
        info.setWordWrap(True)
        layout.addWidget(info)

        self.list_widget = QListWidget(self)
        self.list_widget.setDragDropMode(DRAG_INTERNAL_MOVE)

        visible_set = set(visible_columns)
        ordered = [c for c in visible_columns if c in all_columns] + [
            c for c in all_columns if c not in visible_set
        ]

        for col in ordered:
            item = QListWidgetItem(col)
            item.setFlags(
                item.flags()
                | ITEM_FLAG_CHECKABLE
                | ITEM_FLAG_DRAG
                | ITEM_FLAG_ENABLED
                | ITEM_FLAG_SELECTABLE
            )
            item.setCheckState(
                CHECK_STATE_CHECKED if col in visible_set else CHECK_STATE_UNCHECKED
            )
            self.list_widget.addItem(item)

        layout.addWidget(self.list_widget, 1)

        btn_row = QHBoxLayout()
        select_all_btn = QPushButton("Show All", self)
        deselect_all_btn = QPushButton("Hide All", self)
        up_btn = QPushButton("Up", self)
        down_btn = QPushButton("Down", self)
        btn_row.addWidget(select_all_btn)
        btn_row.addWidget(deselect_all_btn)
        btn_row.addWidget(up_btn)
        btn_row.addWidget(down_btn)
        layout.addLayout(btn_row)

        select_all_btn.clicked.connect(lambda: self._set_all_checked(CHECK_STATE_CHECKED))
        deselect_all_btn.clicked.connect(lambda: self._set_all_checked(CHECK_STATE_UNCHECKED))
        up_btn.clicked.connect(self._move_up)
        down_btn.clicked.connect(self._move_down)

        buttons = QDialogButtonBox(BTN_OK | BTN_CANCEL, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _set_all_checked(self, state):
        for i in range(self.list_widget.count()):
            self.list_widget.item(i).setCheckState(state)

    def _move_up(self):
        row = self.list_widget.currentRow()
        if row > 0:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row - 1, item)
            self.list_widget.setCurrentRow(row - 1)

    def _move_down(self):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count() - 1:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row + 1, item)
            self.list_widget.setCurrentRow(row + 1)

    def get_visible_columns(self):
        result = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == CHECK_STATE_CHECKED:
                result.append(item.text())
        return result


class ArrowTableWidget(QTableWidget):
    """QTableWidget where Up/Down (and Left/Right when not editing) trigger feature navigation."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.on_prev_callback = None
        self.on_next_callback = None

    def keyPressEvent(self, event):
        try:
            if self.state() != EDITING_STATE:
                key = event.key()
                if key in (KEY_UP, KEY_LEFT):
                    if callable(self.on_prev_callback):
                        self.on_prev_callback()
                    event.accept()
                    return
                if key in (KEY_DOWN, KEY_RIGHT):
                    if callable(self.on_next_callback):
                        self.on_next_callback()
                    event.accept()
                    return
        except Exception:
            pass
        super().keyPressEvent(event)


class ZoomToSelectionPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self._quick_zoom_dialog = None

    def initGui(self):
        icon = QIcon(os.path.join(PLUGIN_DIR, "icon.png"))
        self.action = QAction(icon, PLUGIN_TITLE, self.iface.mainWindow())
        self.action.setToolTip(
            f"{PLUGIN_TITLE} (1:{ZOOM_SCALE})  -  {AUTHOR}\n"
            "Search by field, edit with QGIS Attribute Form dropdowns, highlights ONLY the active feature on the map, and supports keyboard arrow navigation."
        )
        self.action.triggered.connect(self.zoom_to_selection)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToVectorMenu(f"&{PLUGIN_TITLE}", self.action)

    def unload(self):
        if self._quick_zoom_dialog is not None:
            try:
                self._quick_zoom_dialog.close()
            except Exception:
                pass
            self._quick_zoom_dialog = None

        if self.action is not None:
            try:
                self.iface.removePluginVectorMenu(f"&{PLUGIN_TITLE}", self.action)
                self.iface.removeToolBarIcon(self.action)
            except Exception:
                pass
            self.action = None

    def _toast(self, message, level=QGIS_INFO):
        try:
            if self.iface and self.iface.messageBar():
                self.iface.messageBar().pushMessage(PLUGIN_TITLE, message, level, 3)
        except Exception:
            pass

    def get_active_vector_layer(self):
        try:
            layer = self.iface.activeLayer()
        except Exception:
            layer = None
        if not is_layer_alive(layer):
            QMessageBox.warning(
                self.iface.mainWindow(),
                PLUGIN_TITLE,
                "Please select a valid vector layer (Shapefile or GeoPackage) in the Layers panel."
            )
            return None
        return layer

    @staticmethod
    def _geom_label_plural(layer):
        try:
            gtype = QgsWkbTypes.geometryType(layer.wkbType())
        except Exception:
            return "features"
        if gtype == getattr(QgsWkbTypes, "PointGeometry", None):
            return "points"
        if gtype == getattr(QgsWkbTypes, "LineGeometry", None):
            return "lines"
        if gtype == getattr(QgsWkbTypes, "PolygonGeometry", None):
            return "polygons"
        return "features"

    @staticmethod
    def _geom_label_singular(layer):
        try:
            gtype = QgsWkbTypes.geometryType(layer.wkbType())
        except Exception:
            return "feature"
        if gtype == getattr(QgsWkbTypes, "PointGeometry", None):
            return "point"
        if gtype == getattr(QgsWkbTypes, "LineGeometry", None):
            return "line"
        if gtype == getattr(QgsWkbTypes, "PolygonGeometry", None):
            return "polygon"
        return "feature"

    @staticmethod
    def _ensure_layer_visible(layer):
        """Ensure the vector layer is checked/visible in the QGIS Layer Tree."""
        if not is_layer_alive(layer):
            return
        try:
            root = QgsProject.instance().layerTreeRoot()
            if root is None:
                return
            node = root.findLayer(layer.id())
            if node is not None and not node.isVisible():
                node.setItemVisibilityChecked(True)
        except Exception:
            pass

    def _bring_layer_to_top(self, layer):
        """Move the active vector layer to the top of the QGIS Layer Tree."""
        if not is_layer_alive(layer):
            return False
        try:
            root = QgsProject.instance().layerTreeRoot()
            if root is None:
                return False
            node = root.findLayer(layer.id())
            if node is None:
                return False
            parent = node.parent()
            if parent is None:
                return False
            cloned = node.clone()
            root.insertChildNode(0, cloned)
            parent.removeChildNode(node)
            try:
                self.iface.setActiveLayer(layer)
            except Exception:
                pass
            return True
        except Exception:
            return False

    def _zoom_and_highlight_feature(self, layer, fid, update_selection=True):
        """Zoom map canvas to feature at 1:128 and highlight active feature safely."""
        if not is_layer_alive(layer):
            return False

        if update_selection:
            try:
                current_sel = list(layer.selectedFeatureIds())
                if current_sel != [fid]:
                    layer.selectByIds([fid])
            except Exception:
                pass

        try:
            feature = layer.getFeature(fid)
        except Exception:
            return False

        if not feature or not feature.isValid():
            return False

        try:
            geom = feature.geometry()
        except Exception:
            return False

        if geom is None or geom.isNull() or geom.isEmpty():
            return False

        try:
            bbox = geom.boundingBox()
            if bbox is None or bbox.isNull() or bbox.isEmpty():
                pt = geom.asPoint() if not geom.isMultipart() else None
                center = pt if pt is not None else bbox.center()
            else:
                center = bbox.center()

            canvas = self.iface.mapCanvas()
            if canvas is None:
                return False

            dest = canvas.mapSettings().destinationCrs()
            if layer.crs().isValid() and dest.isValid() and layer.crs() != dest:
                try:
                    xform = QgsCoordinateTransform(layer.crs(), dest, QgsProject.instance())
                    center = xform.transform(center)
                except Exception:
                    pass

            self._ensure_layer_visible(layer)
            canvas.setCenter(center)
            canvas.zoomScale(ZOOM_SCALE)
            canvas.refresh()
        except Exception:
            return False

        try:
            canvas.flashGeometries([geom], layer.crs())
        except Exception:
            pass
        return True

    @staticmethod
    def _id_field_name(layer):
        try:
            for f in layer.fields():
                if f.name().lower() in ("id", "fid"):
                    return f.name()
        except Exception:
            pass
        return None

    @staticmethod
    def _clean_val(val):
        """Format attribute values cleanly across all QGIS versions."""
        if is_null_value(val):
            return "NULL"
        return str(val)

    @staticmethod
    def _clean_id(val):
        """Return a clean text for an ID value, or None if empty/NULL."""
        if is_null_value(val):
            return None
        txt = str(val).strip()
        if txt == "" or txt.upper() == "NULL":
            return None
        try:
            num = float(txt)
            if num.is_integer():
                return str(int(num))
        except ValueError:
            pass
        return txt

    def _format_quick_zoom_label(self, layer, fid):
        name = self._id_field_name(layer)
        if name:
            try:
                feature = layer.getFeature(fid)
                if feature and feature.isValid():
                    val = self._clean_id(feature[name])
                    if val is not None:
                        return f"{name}: {val}"
            except Exception:
                pass
        return f"Feature #{fid}"

    def _quick_zoom_order(self, layer, ids):
        def fid_key(fid):
            return (0, fid) if fid >= 0 else (1, -fid)

        ids = [int(x) for x in ids]
        name = self._id_field_name(layer)
        if not name:
            return sorted(ids, key=fid_key)

        values = {}
        try:
            req = QgsFeatureRequest().setFilterFids(ids)
            for feat in layer.getFeatures(req):
                values[int(feat.id())] = self._clean_id(feat[name])
        except Exception:
            return sorted(ids, key=fid_key)

        def key(fid):
            val = values.get(fid)
            if val is None:
                return (2, 0.0, "", fid_key(fid))
            try:
                return (0, float(val), "", fid_key(fid))
            except ValueError:
                return (1, 0.0, val.lower(), fid_key(fid))

        return sorted(ids, key=key)

    @staticmethod
    def _settings_key(layer):
        try:
            field_sig = "_".join([f.name() for f in layer.fields()])
            lname = layer.name()
        except Exception:
            field_sig = "default"
            lname = "layer"
        return f"ZoomToSelection/columns_native/{lname}_{hash(field_sig)}"

    def _load_saved_columns(self, layer, all_columns):
        try:
            settings = QgsSettings()
            saved = settings.value(self._settings_key(layer), None)
            if isinstance(saved, list) and saved:
                valid = [c for c in saved if c in all_columns]
                if valid:
                    return valid
        except Exception:
            pass
        return list(all_columns)

    def _save_columns(self, layer, visible_columns):
        try:
            settings = QgsSettings()
            settings.setValue(self._settings_key(layer), visible_columns)
        except Exception:
            pass

    @staticmethod
    def _convert_input_value(field, raw_text):
        """Version-safe type conversion for PyQt5/PyQt6 & QMetaType/QVariant."""
        if raw_text is None:
            return None
        stripped = raw_text.strip()
        is_numeric = False
        try:
            is_numeric = field.isNumeric()
        except Exception:
            pass

        if stripped.upper() == "NULL" or (stripped == "" and is_numeric):
            return None

        tname = (field.typeName() or "").lower()
        if any(k in tname for k in ("int", "long", "short", "serial")):
            if stripped == "":
                return None
            return int(float(stripped))
        if any(k in tname for k in ("real", "double", "float", "numeric", "decimal")):
            if stripped == "":
                return None
            return float(stripped)
        if "bool" in tname:
            if stripped == "":
                return None
            low = stripped.lower()
            if low in ("true", "1", "yes", "t"):
                return True
            if low in ("false", "0", "no", "f"):
                return False
            raise ValueError("Invalid boolean")

        try:
            ftype = field.type()
            int_types = tuple(
                getattr(QVariant, n)
                for n in ("Int", "LongLong", "UInt", "ULongLong")
                if hasattr(QVariant, n)
            )
            if ftype in int_types:
                return None if stripped == "" else int(float(stripped))
            if hasattr(QVariant, "Double") and ftype == QVariant.Double:
                return None if stripped == "" else float(stripped)
            if hasattr(QVariant, "Bool") and ftype == QVariant.Bool:
                if stripped == "":
                    return None
                low = stripped.lower()
                if low in ("true", "1", "yes", "t"):
                    return True
                if low in ("false", "0", "no", "f"):
                    return False
                raise ValueError("Invalid boolean")
        except ValueError:
            raise
        except Exception:
            pass

        return raw_text

    @staticmethod
    def _matches_search(raw_val, query_text):
        """Match exact text/number first or case-insensitive substring."""
        if is_null_value(raw_val):
            return False
        val_str = str(raw_val).strip()
        q_str = query_text.strip()
        if not q_str:
            return False
        if val_str.lower() == q_str.lower():
            return True
        try:
            if float(val_str) == float(q_str):
                return True
        except ValueError:
            pass
        return q_str.lower() in val_str.lower()

    def _open_multi_feature_quick_zoom(self, layer, ids, from_user_selection=False):
        """Open a non-modal Editable Attribute Table Quick Zoom navigator."""
        if getattr(self, "_quick_zoom_dialog", None) is not None:
            try:
                self._quick_zoom_dialog.close()
            except Exception:
                pass
            self._quick_zoom_dialog = None

        saved_ids = [int(x) for x in ids]
        plural = self._geom_label_plural(layer)
        singular = self._geom_label_singular(layer)
        singular_cap = singular.capitalize()

        try:
            all_columns = [f.name() for f in layer.fields()]
        except Exception:
            all_columns = []

        if not all_columns:
            QMessageBox.information(
                self.iface.mainWindow(),
                PLUGIN_TITLE,
                "This layer has no attribute fields."
            )
            return

        visible_columns = self._load_saved_columns(layer, all_columns)

        def fetch_features_data():
            data = {}
            if not is_layer_alive(layer):
                return data
            try:
                req = QgsFeatureRequest().setFilterFids(saved_ids)
                for feat in layer.getFeatures(req):
                    row_dict = {}
                    for fname in all_columns:
                        try:
                            row_dict[fname] = self._clean_val(feat[fname])
                        except Exception:
                            row_dict[fname] = "NULL"
                    data[int(feat.id())] = row_dict
            except Exception:
                pass
            return data

        features_data = fetch_features_data()

        dialog = QDialog(self.iface.mainWindow())
        dialog.setWindowTitle(f"{PLUGIN_TITLE} — {layer.name()}")
        dialog.resize(760, 510)
        dialog.setWindowModality(WINDOW_NON_MODAL)
        layout = QVBoxLayout(dialog)

        # Search bar directly above the Editing bar
        search_bar = QHBoxLayout()
        search_lbl = QLabel("Field:", dialog)
        search_lbl.setStyleSheet("font-weight: 600;")

        field_combo = QgsFieldComboBox(dialog)
        field_combo.setLayer(layer)
        field_combo.setMinimumWidth(160)

        search_input = QLineEdit(dialog)
        search_input.setPlaceholderText("Enter value to search...")
        search_input.setClearButtonEnabled(True)

        search_btn = QPushButton("Search", dialog)
        search_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        search_btn.setStyleSheet(
            "QPushButton { background-color: #0f766e; color: #ffffff; border: 1px solid #115e59; "
            "border-radius: 5px; padding: 5px 12px; font-weight: 700; }"
            "QPushButton:hover { background-color: #115e59; }"
            "QPushButton:pressed { background-color: #134e4a; }"
        )

        search_count_lbl = QLabel("", dialog)
        search_count_lbl.setVisible(False)
        search_count_lbl.setStyleSheet(
            "QLabel { background-color: #ecfdf5; color: #065f46; border: 1px solid #6ee7b7; "
            "border-radius: 5px; padding: 4px 10px; font-weight: 700; }"
        )

        search_bar.addWidget(search_lbl)
        search_bar.addWidget(field_combo)
        search_bar.addWidget(search_input, 1)
        search_bar.addWidget(search_btn)
        search_bar.addWidget(search_count_lbl)
        layout.addLayout(search_bar)

        # Top toolbar (Editing bar)
        top_bar = QHBoxLayout()
        title = QLabel(f"Layer: {layer.name()}  |  Active: 1 / {len(saved_ids)} {plural}")
        title.setStyleSheet("font-weight: 700;")
        top_bar.addWidget(title)
        top_bar.addStretch()

        edit_btn = QPushButton("Editing: OFF", dialog)
        edit_btn.setCheckable(True)
        edit_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        edit_btn.setToolTip("Turn layer Edit Mode ON or OFF")

        save_btn = QPushButton("Save Edits", dialog)
        save_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        save_btn.setToolTip("Save attribute changes to the layer")

        organize_btn = QPushButton("Organize Columns...", dialog)
        organize_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        organize_btn.setToolTip("Show, hide, or reorder attribute columns (or right-click table header)")
        organize_btn.setStyleSheet(
            "QPushButton { background-color: #eef2ff; color: #1e3a8a; border: 1px solid #c7d2fe; "
            "border-radius: 5px; padding: 5px 10px; font-weight: 600; }"
            "QPushButton:hover { background-color: #e0e7ff; border-color: #a5b4fc; }"
            "QPushButton:pressed { background-color: #c7d2fe; }"
        )

        top_to_btn = QPushButton("Bring to Top", dialog)
        top_to_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        top_to_btn.setToolTip("Move this layer to the top of the QGIS Layers panel")
        top_to_btn.setStyleSheet(
            "QPushButton { background-color: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; "
            "border-radius: 5px; padding: 5px 10px; font-weight: 600; }"
            "QPushButton:hover { background-color: #dcfce7; border-color: #86efac; }"
            "QPushButton:pressed { background-color: #bbf7d0; }"
        )

        def on_bring_to_top():
            if self._bring_layer_to_top(layer):
                self._toast(f"Moved '{layer.name()}' to the top of Layers.")
            else:
                self._toast("Could not move layer to top.", QGIS_WARNING)

        top_to_btn.clicked.connect(on_bring_to_top)

        top_bar.addWidget(top_to_btn)
        top_bar.addWidget(edit_btn)
        top_bar.addWidget(save_btn)
        top_bar.addWidget(organize_btn)
        layout.addLayout(top_bar)

        # Table widget with QGIS Attribute Form Dropdown Delegate
        table = ArrowTableWidget(dialog)
        table.setSelectionBehavior(SELECT_ROWS)
        table.setSelectionMode(SINGLE_SELECTION)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setDefaultSectionSize(24)
        table.setStyleSheet(
            "QTableWidget::item:selected, QTableWidget::item:selected:!active "
            "{ background-color: #2563eb; color: #ffffff; font-weight: 700; }"
        )
        form_delegate = AttributeFormDelegate(layer, table, table)
        table.setItemDelegate(form_delegate)

        header = table.horizontalHeader()
        header.setSectionsMovable(True)
        header.setSectionResizeMode(HEADER_INTERACTIVE)
        header.setStretchLastSection(True)
        header.setContextMenuPolicy(CONTEXT_CUSTOM_MENU)

        state = {
            "index": 0,
            "visible_cols": list(visible_columns),
            "rebuilding": False,
            "navigating": False
        }

        def sync_edit_ui():
            if not is_layer_alive(layer):
                return
            try:
                if field_combo.layer() != layer:
                    field_combo.setLayer(layer)
                is_editable = bool(layer.isEditable())
                edit_btn.blockSignals(True)
                edit_btn.setChecked(is_editable)
                edit_btn.blockSignals(False)

                if is_editable:
                    edit_btn.setText("Editing: ON")
                    edit_btn.setStyleSheet(
                        "QPushButton { background-color: #fef08a; color: #713f12; border: 1px solid #eab308; "
                        "border-radius: 5px; padding: 5px 11px; font-weight: 700; }"
                        "QPushButton:hover { background-color: #fde047; }"
                    )
                    table.setEditTriggers(DOUBLE_CLICKED | EDIT_KEY_PRESSED | SELECTED_CLICKED)
                else:
                    edit_btn.setText("Editing: OFF")
                    edit_btn.setStyleSheet(
                        "QPushButton { background-color: #f8fafc; color: #334155; border: 1px solid #cbd5e1; "
                        "border-radius: 5px; padding: 5px 11px; font-weight: 600; }"
                        "QPushButton:hover { background-color: #f1f5f9; border-color: #94a3b8; }"
                    )
                    table.setEditTriggers(NO_EDIT_TRIGGERS)

                save_btn.setEnabled(is_editable)
                if is_editable and layer.isModified():
                    save_btn.setStyleSheet(
                        "QPushButton { background-color: #16a34a; color: #ffffff; border: 1px solid #15803d; "
                        "border-radius: 5px; padding: 5px 12px; font-weight: 700; }"
                        "QPushButton:hover { background-color: #15803d; }"
                        "QPushButton:pressed { background-color: #166534; }"
                    )
                elif is_editable:
                    save_btn.setStyleSheet(
                        "QPushButton { background-color: #dcfce7; color: #166534; border: 1px solid #86efac; "
                        "border-radius: 5px; padding: 5px 12px; font-weight: 700; }"
                        "QPushButton:hover { background-color: #bbf7d0; }"
                    )
                else:
                    save_btn.setStyleSheet(
                        "QPushButton:disabled { background-color: #f1f5f9; color: #94a3b8; "
                        "border: 1px solid #e2e8f0; border-radius: 5px; padding: 5px 12px; font-weight: 600; }"
                    )
            except Exception:
                pass

        def get_current_visual_order():
            cols = []
            try:
                for v_idx in range(table.columnCount()):
                    l_idx = header.logicalIndex(v_idx)
                    item = table.horizontalHeaderItem(l_idx)
                    if item:
                        cols.append(item.text())
            except Exception:
                pass
            return cols

        def format_cell_display(col_name, raw_val_str):
            """Show friendly label if field has a QGIS ValueMap/ValueRelation, while keeping raw value."""
            if not is_layer_alive(layer):
                return raw_val_str
            field_idx = layer.fields().indexOf(col_name)
            options = get_field_dropdown_options(layer, field_idx)
            if options:
                for disp, opt_val in options:
                    opt_str = "NULL" if is_null_value(opt_val) else str(opt_val)
                    if opt_str == raw_val_str and disp != raw_val_str:
                        return f"{disp} [{raw_val_str}]"
            return raw_val_str

        def populate_table(cols_to_show):
            state["rebuilding"] = True
            try:
                state["visible_cols"] = list(cols_to_show)
                table.clear()
                table.setRowCount(len(saved_ids))
                table.setColumnCount(len(cols_to_show))
                table.setHorizontalHeaderLabels(cols_to_show)
                table.setVerticalHeaderLabels([str(i + 1) for i in range(len(saved_ids))])

                for r_idx, fid in enumerate(saved_ids):
                    f_data = features_data.get(fid, {})
                    for c_idx, col_name in enumerate(cols_to_show):
                        val_str = f_data.get(col_name, "")
                        disp_str = format_cell_display(col_name, val_str)
                        cell = QTableWidgetItem(disp_str)
                        cell.setData(USER_ROLE, fid)
                        cell.setData(USER_ROLE + 1, val_str)
                        if val_str == "NULL":
                            cell.setForeground(GRAY_COLOR)
                        table.setItem(r_idx, c_idx, cell)

                table.resizeColumnsToContents()
                for c_idx in range(table.columnCount()):
                    if table.columnWidth(c_idx) > 220:
                        table.setColumnWidth(c_idx, 220)
                    elif table.columnWidth(c_idx) < 65:
                        table.setColumnWidth(c_idx, 65)

                if 0 <= state["index"] < len(saved_ids):
                    table.selectRow(state["index"])
            finally:
                state["rebuilding"] = False

        def on_item_changed(item):
            if state["rebuilding"] or not is_layer_alive(layer):
                return
            try:
                if not layer.isEditable():
                    return
                row = item.row()
                col = item.column()
                if row < 0 or row >= len(saved_ids):
                    return

                header_item = table.horizontalHeaderItem(col)
                if not header_item:
                    return
                col_name = header_item.text()
                fid = saved_ids[row]
                field_idx = layer.fields().indexOf(col_name)
                if field_idx < 0:
                    return

                field = layer.fields().field(field_idx)
                raw_text = item.text()

                try:
                    converted_val = self._convert_input_value(field, raw_text)
                except ValueError:
                    QMessageBox.warning(
                        dialog,
                        "Invalid Value",
                        f"Value '{raw_text}' is not valid for field '{col_name}' ({field.typeName()})."
                    )
                    state["rebuilding"] = True
                    prev_raw = features_data.get(fid, {}).get(col_name, "")
                    item.setText(format_cell_display(col_name, prev_raw))
                    item.setData(USER_ROLE + 1, prev_raw)
                    state["rebuilding"] = False
                    return

                if layer.changeAttributeValue(fid, field_idx, converted_val):
                    clean_raw = self._clean_val(converted_val)
                    clean_display = format_cell_display(col_name, clean_raw)
                    features_data.setdefault(fid, {})[col_name] = clean_raw
                    state["rebuilding"] = True
                    item.setText(clean_display)
                    item.setData(USER_ROLE + 1, clean_raw)
                    if clean_raw == "NULL":
                        item.setForeground(GRAY_COLOR)
                    else:
                        item.setData(FOREGROUND_ROLE, None)
                    state["rebuilding"] = False
                    sync_edit_ui()
                    self.iface.mapCanvas().refresh()
                else:
                    self._toast(f"Could not update '{col_name}'.", QGIS_WARNING)
                    state["rebuilding"] = True
                    prev_raw = features_data.get(fid, {}).get(col_name, "")
                    item.setText(format_cell_display(col_name, prev_raw))
                    item.setData(USER_ROLE + 1, prev_raw)
                    state["rebuilding"] = False
            except Exception:
                state["rebuilding"] = False

        table.itemChanged.connect(on_item_changed)

        def on_toggle_editing():
            if not is_layer_alive(layer):
                return
            try:
                if not layer.isEditable():
                    if not layer.startEditing():
                        QMessageBox.warning(
                            dialog,
                            "Toggle Editing",
                            f"Could not start editing on layer '{layer.name()}'."
                        )
                    sync_edit_ui()
                else:
                    if layer.isModified():
                        reply = QMessageBox.question(
                            dialog,
                            "Stop Editing",
                            f"Do you want to save changes to layer '{layer.name()}' before stopping edit mode?",
                            MSG_SAVE | MSG_DISCARD | MSG_CANCEL,
                            MSG_SAVE
                        )
                        if reply == MSG_CANCEL:
                            sync_edit_ui()
                            return
                        elif reply == MSG_SAVE:
                            if not layer.commitChanges():
                                errs = "\n".join(layer.commitErrors())
                                QMessageBox.critical(dialog, "Save Error", f"Failed to save changes:\n{errs}")
                                sync_edit_ui()
                                return
                            self._toast("Changes saved successfully.")
                        elif reply == MSG_DISCARD:
                            layer.rollBack()
                            features_data.clear()
                            features_data.update(fetch_features_data())
                            populate_table(get_current_visual_order() or state["visible_cols"])
                            self._toast("Uncommitted changes discarded.")
                    else:
                        layer.rollBack()
                    sync_edit_ui()
                    self.iface.mapCanvas().refresh()
            except Exception:
                pass

        def on_save_edits():
            if not is_layer_alive(layer):
                return
            try:
                if not layer.isEditable():
                    return
                if not layer.isModified():
                    self._toast("No unsaved changes.")
                    return

                if layer.commitChanges():
                    layer.startEditing()
                    features_data.clear()
                    features_data.update(fetch_features_data())
                    populate_table(get_current_visual_order() or state["visible_cols"])
                    sync_edit_ui()
                    self.iface.mapCanvas().refresh()
                    self._toast(f"Saved edits to '{layer.name()}'.")
                else:
                    errs = "\n".join(layer.commitErrors())
                    QMessageBox.critical(dialog, "Save Error", f"Failed to save changes:\n{errs}")
            except Exception:
                pass

        edit_btn.clicked.connect(on_toggle_editing)
        save_btn.clicked.connect(on_save_edits)

        def on_attr_changed(*_args):
            sync_edit_ui()

        try:
            layer.editingStarted.connect(sync_edit_ui)
            layer.editingStopped.connect(sync_edit_ui)
            layer.attributeValueChanged.connect(on_attr_changed)
        except Exception:
            pass

        def on_section_moved(logical_idx, old_visual_idx, new_visual_idx):
            if state["rebuilding"]:
                return
            try:
                new_order = get_current_visual_order()
                if new_order:
                    state["visible_cols"] = new_order
                    self._save_columns(layer, new_order)
            except Exception:
                pass

        header.sectionMoved.connect(on_section_moved)

        def open_organize_dialog():
            try:
                current_cols = get_current_visual_order() or state["visible_cols"]
                dlg = ColumnConfigDialog(all_columns, current_cols, dialog)
                if exec_dialog(dlg) == DIALOG_ACCEPTED:
                    chosen = dlg.get_visible_columns()
                    if not chosen:
                        QMessageBox.warning(dialog, "Organize Columns", "At least one column must be visible.")
                        return
                    self._save_columns(layer, chosen)
                    populate_table(chosen)
            except Exception:
                pass

        def sort_rows_by_column(col_idx, descending=False):
            if col_idx < 0 or len(saved_ids) <= 1:
                return
            try:
                current_fid = saved_ids[state["index"]] if 0 <= state["index"] < len(saved_ids) else None

                def parse_sort_key(fid):
                    header_item = table.horizontalHeaderItem(col_idx)
                    col_name = header_item.text() if header_item else ""
                    raw = features_data.get(fid, {}).get(col_name, "")
                    if raw == "" or raw.upper() == "NULL":
                        return (2, 0.0, "")
                    try:
                        return (0, float(raw), "")
                    except ValueError:
                        return (1, 0.0, raw.lower())

                saved_ids.sort(key=parse_sort_key, reverse=descending)
                cols_now = get_current_visual_order() or state["visible_cols"]
                if current_fid in saved_ids:
                    state["index"] = saved_ids.index(current_fid)
                else:
                    state["index"] = 0
                populate_table(cols_now)
                go_to(state["index"])
            except Exception:
                pass

        def on_header_context_menu(pos):
            try:
                col_idx = header.logicalIndexAt(pos)
                if col_idx < 0:
                    return
                menu = QMenu(dialog)
                asc_act = menu.addAction("Sort Ascending")
                desc_act = menu.addAction("Sort Descending")
                asc_act.triggered.connect(lambda _checked=False, c=col_idx: sort_rows_by_column(c, False))
                desc_act.triggered.connect(lambda _checked=False, c=col_idx: sort_rows_by_column(c, True))
                exec_menu(menu, header.mapToGlobal(pos))
            except Exception:
                pass

        header.customContextMenuRequested.connect(on_header_context_menu)
        organize_btn.clicked.connect(open_organize_dialog)

        populate_table(visible_columns)
        sync_edit_ui()
        layout.addWidget(table, 1)

        # Navigation Buttons (Mouse click + Keyboard Arrow keys)
        buttons = QHBoxLayout()
        previous_btn = QPushButton("Previous Zoom (↑ / ←)", dialog)
        zoom_btn = QPushButton("Zoom (Enter)", dialog)
        next_btn = QPushButton("Next Zoom (↓ / →)", dialog)
        previous_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        zoom_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        next_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        previous_btn.setStyleSheet(
            "QPushButton { background-color: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 5px; padding: 6px 12px; font-weight: 600; }"
            "QPushButton:hover { background-color: #e2e8f0; }"
        )
        zoom_btn.setStyleSheet(
            "QPushButton { background-color: #2563eb; color: #ffffff; border: 1px solid #1d4ed8; "
            "border-radius: 5px; padding: 6px 14px; font-weight: 700; }"
            "QPushButton:hover { background-color: #1d4ed8; }"
        )
        next_btn.setStyleSheet(
            "QPushButton { background-color: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 5px; padding: 6px 12px; font-weight: 600; }"
            "QPushButton:hover { background-color: #e2e8f0; }"
        )

        buttons.addWidget(previous_btn)
        buttons.addWidget(zoom_btn)
        buttons.addWidget(next_btn)
        layout.addLayout(buttons)

        # Bottom-left corner mode dropdown button (QGIS Attribute Table style)
        bottom_sep = QFrame(dialog)
        bottom_sep.setFrameShape(getattr(QFrame, "HLine", None) or QFrame.Shape.HLine)
        bottom_sep.setFrameShadow(getattr(QFrame, "Sunken", None) or QFrame.Shadow.Sunken)
        layout.addWidget(bottom_sep)

        bottom_corner_bar = QHBoxLayout()
        bottom_corner_bar.setContentsMargins(0, 0, 0, 0)

        mode_btn = QToolButton(dialog)
        mode_btn.setPopupMode(MENU_BUTTON_POPUP)
        mode_btn.setToolButtonStyle(TOOL_TEXT_BESIDE_ICON)
        mode_btn.setFocusPolicy(FOCUS_NO_FOCUS)
        mode_btn.setMinimumHeight(26)
        mode_btn.setStyleSheet(
            "QToolButton { background-color: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 4px; padding: 3px 22px 3px 8px; font-weight: 600; }"
            "QToolButton:hover { background-color: #e2e8f0; border-color: #94a3b8; }"
        )

        mode_menu = QMenu(mode_btn)
        selected_mode_icon = QIcon(":/images/themes/default/mActionZoomToSelected.svg")
        all_mode_icon = QIcon(":/images/themes/default/mActionZoomFullExtent.svg")

        act_show_selected = QAction("Show Selected Features", mode_menu)
        act_show_all = QAction("Show All Features", mode_menu)
        if not selected_mode_icon.isNull():
            act_show_selected.setIcon(selected_mode_icon)
        if not all_mode_icon.isNull():
            act_show_all.setIcon(all_mode_icon)

        mode_menu.addAction(act_show_selected)
        mode_menu.addAction(act_show_all)
        mode_btn.setMenu(mode_menu)

        state["view_mode"] = "selected" if from_user_selection else "all"

        def update_mode_button_ui(mode):
            state["view_mode"] = mode
            if mode == "selected":
                mode_btn.setText("Show Selected Features")
                if not selected_mode_icon.isNull():
                    mode_btn.setIcon(selected_mode_icon)
            else:
                mode_btn.setText("Show All Features")
                if not all_mode_icon.isNull():
                    mode_btn.setIcon(all_mode_icon)

        update_mode_button_ui(state["view_mode"])

        bottom_corner_bar.addWidget(mode_btn)
        bottom_corner_bar.addStretch()
        layout.addLayout(bottom_corner_bar)

        def go_to(index, sync_map_selection=True):
            if not saved_ids or state.get("navigating"):
                return
            if not is_layer_alive(layer):
                self._toast("Target layer is no longer available.")
                return
            state["navigating"] = True
            try:
                state["index"] = max(0, min(len(saved_ids) - 1, int(index)))
                current_fid = saved_ids[state["index"]]

                table.blockSignals(True)
                try:
                    table.selectRow(state["index"])
                    item_to_show = table.item(state["index"], 0)
                    if item_to_show is not None:
                        table.scrollToItem(item_to_show, ENSURE_VISIBLE)
                finally:
                    table.blockSignals(False)

                title.setText(f"Layer: {layer.name()}  |  Active: {state['index'] + 1} / {len(saved_ids)} {plural}")

                if not self._zoom_and_highlight_feature(layer, current_fid, update_selection=sync_map_selection):
                    self._toast(f"{singular_cap} {state['index'] + 1} has no geometry.")
                    return

                label_text = self._format_quick_zoom_label(layer, current_fid)
                if len(saved_ids) == 1:
                    self._toast(f"Zoomed to selected {singular} ({label_text})  -  1:{ZOOM_SCALE}")
                else:
                    self._toast(f"{singular_cap} {state['index'] + 1} of {len(saved_ids)} ({label_text})")
            except Exception:
                pass
            finally:
                state["navigating"] = False

        def reload_table_with_ids(new_ids, focus_fid=None, sync_map=True):
            ordered_ids = self._quick_zoom_order(layer, new_ids)
            saved_ids.clear()
            saved_ids.extend(ordered_ids)
            features_data.clear()
            features_data.update(fetch_features_data())
            if focus_fid is not None and focus_fid in saved_ids:
                state["index"] = saved_ids.index(focus_fid)
            else:
                state["index"] = 0
            cols_now = get_current_visual_order() or state["visible_cols"]
            populate_table(cols_now)
            if saved_ids:
                go_to(state["index"], sync_map_selection=sync_map)
            else:
                title.setText(f"Layer: {layer.name()}  |  Active: 0 / 0 {plural}")

        def apply_view_mode(mode):
            if not is_layer_alive(layer):
                return
            update_mode_button_ui(mode)
            current_fid = saved_ids[state["index"]] if 0 <= state["index"] < len(saved_ids) else None

            if mode == "selected":
                try:
                    sel_ids = [int(x) for x in layer.selectedFeatureIds()]
                except Exception:
                    sel_ids = []
                if not sel_ids:
                    self._toast(f"No {plural} are currently selected in '{layer.name()}'.", QGIS_WARNING)
                    return
                reload_table_with_ids(sel_ids, focus_fid=current_fid, sync_map=False)
                self._toast(f"Showing {len(saved_ids)} selected {plural}.")
            else:
                try:
                    all_ids = [int(x) for x in layer.allFeatureIds()]
                except Exception:
                    all_ids = []
                if not all_ids:
                    self._toast(f"No {plural} found in '{layer.name()}'.", QGIS_WARNING)
                    return
                reload_table_with_ids(all_ids, focus_fid=current_fid, sync_map=False)
                self._toast(f"Showing all {len(saved_ids)} {plural}.")

        act_show_selected.triggered.connect(lambda _chk=False: apply_view_mode("selected"))
        act_show_all.triggered.connect(lambda _chk=False: apply_view_mode("all"))
        mode_btn.clicked.connect(lambda _chk=False: apply_view_mode(state["view_mode"]))

        def on_search_and_zoom():
            if not is_layer_alive(layer):
                return
            selected_field = field_combo.currentField()
            query_text = search_input.text().strip()
            if not selected_field:
                self._toast("Please select a field.", QGIS_WARNING)
                return
            if not query_text:
                search_count_lbl.setVisible(False)
                self._toast("Please enter a search value.", QGIS_WARNING)
                return

            matched_fids = []
            try:
                for feat in layer.getFeatures():
                    if self._matches_search(feat[selected_field], query_text):
                        matched_fids.append(int(feat.id()))
            except Exception:
                matched_fids = []

            if not matched_fids:
                search_count_lbl.setText("Matched: 0")
                search_count_lbl.setStyleSheet(
                    "QLabel { background-color: #fef2f2; color: #991b1b; border: 1px solid #fca5a5; "
                    "border-radius: 5px; padding: 4px 10px; font-weight: 700; }"
                )
                search_count_lbl.setVisible(True)
                QMessageBox.information(
                    dialog,
                    PLUGIN_TITLE,
                    f"No {plural} found where '{selected_field}' matches '{query_text}'."
                )
                return

            try:
                layer.selectByIds(matched_fids)
            except Exception:
                pass

            match_count = len(matched_fids)
            match_word = singular if match_count == 1 else plural
            search_count_lbl.setText(f"Matched: {match_count} {match_word}")
            search_count_lbl.setStyleSheet(
                "QLabel { background-color: #ecfdf5; color: #065f46; border: 1px solid #6ee7b7; "
                "border-radius: 5px; padding: 4px 10px; font-weight: 700; }"
            )
            search_count_lbl.setVisible(True)

            # Switch to Show Selected Features mode so all matched features load together
            update_mode_button_ui("selected")
            ordered_matches = self._quick_zoom_order(layer, matched_fids)
            first_fid = ordered_matches[0]
            reload_table_with_ids(ordered_matches, focus_fid=first_fid, sync_map=False)

            if match_count == 1:
                self._toast(f"Matched 1 {singular} ({selected_field} = '{query_text}') — zoomed at 1:{ZOOM_SCALE}")
            else:
                self._toast(f"Matched & selected {match_count} {plural}; loaded all in Show Selected Features.")

        search_btn.clicked.connect(on_search_and_zoom)
        search_input.returnPressed.connect(on_search_and_zoom)

        def go_prev():
            if state["index"] > 0:
                go_to(state["index"] - 1, sync_map_selection=True)

        def go_next():
            if state["index"] < len(saved_ids) - 1:
                go_to(state["index"] + 1, sync_map_selection=True)

        previous_btn.clicked.connect(go_prev)
        zoom_btn.clicked.connect(lambda: go_to(state["index"], sync_map_selection=True))
        next_btn.clicked.connect(go_next)

        table.on_prev_callback = go_prev
        table.on_next_callback = go_next

        def handle_arrow_shortcut(direction):
            try:
                if table.state() == EDITING_STATE or search_input.hasFocus():
                    return
                if direction == "prev":
                    go_prev()
                else:
                    go_next()
            except Exception:
                pass

        for seq in (KEY_UP, KEY_LEFT):
            sc = QShortcut(QKeySequence(seq), dialog)
            sc.setContext(SHORTCUT_WIDGET_CHILDREN)
            sc.activated.connect(lambda: handle_arrow_shortcut("prev"))

        for seq in (KEY_DOWN, KEY_RIGHT):
            sc = QShortcut(QKeySequence(seq), dialog)
            sc.setContext(SHORTCUT_WIDGET_CHILDREN)
            sc.activated.connect(lambda: handle_arrow_shortcut("next"))

        def on_selection_changed():
            if state["rebuilding"] or state.get("navigating"):
                return
            try:
                sel_model = table.selectionModel()
                if sel_model is None:
                    return
                selected_rows = sel_model.selectedRows()
                if selected_rows:
                    row = selected_rows[0].row()
                    if row != state["index"]:
                        go_to(row, sync_map_selection=True)
            except Exception:
                pass

        table.selectionModel().selectionChanged.connect(on_selection_changed)

        go_to(0, sync_map_selection=not from_user_selection)
        table.setFocus()

        def on_dialog_finished(_result):
            try:
                if is_layer_alive(layer):
                    layer.editingStarted.disconnect(sync_edit_ui)
                    layer.editingStopped.disconnect(sync_edit_ui)
                    layer.attributeValueChanged.disconnect(on_attr_changed)
            except Exception:
                pass
            self._quick_zoom_dialog = None

        self._quick_zoom_dialog = dialog
        dialog.finished.connect(on_dialog_finished)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def zoom_to_selection(self):
        """Loads selected features (or all features if none selected) into Quick Zoom at 1:128."""
        try:
            layer = self.get_active_vector_layer()
            if not layer:
                return

            null_geom = getattr(QgsWkbTypes, "NullGeometry", None)
            if QgsWkbTypes.geometryType(layer.wkbType()) == null_geom:
                QMessageBox.warning(
                    self.iface.mainWindow(),
                    PLUGIN_TITLE,
                    "The active layer has no geometry."
                )
                return

            try:
                selected_ids = [int(x) for x in layer.selectedFeatureIds()]
            except Exception:
                selected_ids = []

            has_user_selection = len(selected_ids) > 0
            if has_user_selection:
                target_ids = selected_ids
            else:
                try:
                    target_ids = [int(x) for x in layer.allFeatureIds()]
                except Exception:
                    target_ids = []

            if not target_ids:
                QMessageBox.information(
                    self.iface.mainWindow(),
                    PLUGIN_TITLE,
                    "The active layer contains no features."
                )
                return

            ids = self._quick_zoom_order(layer, target_ids)
            self._open_multi_feature_quick_zoom(layer, ids, from_user_selection=has_user_selection)
        except Exception as exc:
            self._toast(f"{PLUGIN_TITLE} error: {exc}", QGIS_WARNING)
