/*
 * SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * Behavior follows the built-in Keyboard Layout widget
 * (plasma-desktop/applets/keyboardlayout); only the flags differ.
 */
pragma ComponentBehavior: Bound

import QtQuick

import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.workspace.components
import org.kde.kirigami as Kirigami

import "../code/flagsets.js" as FlagSets

PlasmoidItem {
    id: root

    /* 0: label, 1: flag, 2: label over flag (see config/main.xml) */
    readonly property int displayStyle: Plasmoid.configuration.displayStyle
    readonly property string flagSet: Plasmoid.configuration.flagSet

    preferredRepresentation: fullRepresentation
    toolTipMainText: Plasmoid.title
    toolTipSubText: "" /* set by fullRepresentation */

    readonly property bool inEmbeddedContainment: Plasmoid.containment.containmentType === PlasmaCore.Containment.CustomEmbedded

    /* Local path of a layout's flag file, for QIcon-based APIs (menu actions) */
    function flagFilePath(layout: string): string {
        const path = FlagSets.flagPath(root.flagSet, layout, Kirigami.Units.iconSizes.small);
        if (!path) {
            return "";
        }
        return decodeURIComponent(Qt.resolvedUrl("../" + path).toString().replace(/^file:\/\//, ""));
    }

    fullRepresentation: KeyboardLayoutSwitcher {
        id: switcher

        hoverEnabled: true
        Plasmoid.status: hasMultipleKeyboardLayouts ? PlasmaCore.Types.ActiveStatus
                       : root.inEmbeddedContainment ? PlasmaCore.Types.HiddenStatus
                       : PlasmaCore.Types.PassiveStatus

        Binding {
            root.toolTipSubText: switcher.layoutNames.longName
        }

        PlasmaCore.ToolTipArea {
            anchors.fill: parent
            mainText: root.toolTipMainText
            subText: root.toolTipSubText
        }

        /* One context menu entry per layout */
        Instantiator {
            model: switcher.keyboardLayout.layoutsList
            delegate: PlasmaCore.Action {
                required property string longName
                required property string shortName
                required property int index

                text: longName
                icon.name: root.flagFilePath(shortName)
                onTriggered: switcher.keyboardLayout.layout = index
            }
            onObjectAdded: (index, object) => {
                Plasmoid.contextualActions.push(object);
            }
            onObjectRemoved: (index, object) => {
                Plasmoid.contextualActions.splice(Plasmoid.contextualActions.indexOf(object), 1);
            }
        }

        Connections {
            target: Plasmoid

            function onActivated() {
                switcher.keyboardLayout.switchToNextLayout();
            }
        }

        FlagIcon {
            id: flag

            anchors.fill: parent

            layout: switcher.layoutNames.shortName
            flagSet: root.flagSet
            badgeText: root.displayStyle === 2 ? label.text : ""
            visible: valid && root.displayStyle !== 0
        }

        PlasmaComponents3.Label {
            id: label

            anchors.centerIn: parent
            width: Math.min(switcher.width, switcher.height)
            height: width

            visible: root.displayStyle === 0 || !flag.valid

            font.pointSize: height || Kirigami.Theme.defaultFont.pointSize
            fontSizeMode: Text.Fit
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            text: switcher.layoutNames.displayName || switcher.layoutNames.shortName
            textFormat: Text.PlainText
        }
    }
}
