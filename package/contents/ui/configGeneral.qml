/*
 * SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2

import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import org.kde.plasma.workspace.keyboardlayout

import "../code/flagsets.js" as FlagSets

KCM.SimpleKCM {
    id: root

    property int cfg_displayStyle
    property string cfg_flagSet

    KeyboardLayout { id: keyboardLayout }

    readonly property var currentLayout: keyboardLayout.layoutsList.length ? keyboardLayout.layoutsList[keyboardLayout.layout]
                                                                           : { shortName: "", displayName: "", longName: "" }
    readonly property string labelText: currentLayout.displayName || currentLayout.shortName

    Kirigami.FormLayout {
        QQC2.ButtonGroup { id: displayStyleGroup }

        QQC2.RadioButton {
            Kirigami.FormData.label: i18nc("@title:group of radio buttons, options are language codes or images", "Display style:")
            QQC2.ButtonGroup.group: displayStyleGroup
            text: root.labelText
            checked: root.cfg_displayStyle === 0
            onToggled: root.cfg_displayStyle = 0
        }

        RowLayout {
            spacing: Kirigami.Units.smallSpacing

            QQC2.RadioButton {
                id: flagRadio
                QQC2.ButtonGroup.group: displayStyleGroup
                checked: root.cfg_displayStyle === 1
                onToggled: root.cfg_displayStyle = 1
            }
            FlagIcon {
                id: flagPreview
                Layout.preferredWidth: Kirigami.Units.iconSizes.medium
                Layout.preferredHeight: Kirigami.Units.iconSizes.medium
                layout: root.currentLayout.shortName
                flagSet: root.cfg_flagSet
                visible: valid
                TapHandler { onTapped: flagRadio.click() }
            }
            Kirigami.Icon {
                Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
                Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
                source: "emblem-warning"
                visible: !flagPreview.visible
            }
            QQC2.Label {
                text: i18nc("@info:placeholder Make this translation as short as possible", "No flag available")
                visible: !flagPreview.visible
            }
        }

        RowLayout {
            spacing: Kirigami.Units.smallSpacing

            QQC2.RadioButton {
                id: labelOverFlagRadio
                QQC2.ButtonGroup.group: displayStyleGroup
                checked: root.cfg_displayStyle === 2
                onToggled: root.cfg_displayStyle = 2
            }
            FlagIcon {
                Layout.preferredWidth: Kirigami.Units.iconSizes.medium
                Layout.preferredHeight: Kirigami.Units.iconSizes.medium
                layout: root.currentLayout.shortName
                flagSet: root.cfg_flagSet
                badgeText: root.labelText
                visible: valid
                TapHandler { onTapped: labelOverFlagRadio.click() }
            }
        }

        QQC2.ComboBox {
            Kirigami.FormData.label: i18nc("@label:listbox", "Flag icons:")
            model: FlagSets.sets
            textRole: "name"
            valueRole: "id"
            /*
             * Not indexOfValue(): it returns -1 until the model is loaded and
             * the binding is not re-evaluated afterwards, so the saved set
             * would show as the first one.
             */
            currentIndex: Math.max(0, FlagSets.sets.findIndex(set => set.id === root.cfg_flagSet))
            onActivated: root.cfg_flagSet = currentValue
        }

        Item {
            Kirigami.FormData.isSection: true
        }

        QQC2.Button {
            text: i18nc("@action:button opens kcm_keyboard", "Configure Layouts…")
            icon.name: "preferences-desktop-keyboard"
            onClicked: KCM.KCMLauncher.openSystemSettings("kcm_keyboard", "--tab=layouts")
        }
    }
}
