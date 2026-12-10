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
import org.kde.plasma.workspace.components
import org.kde.kirigami as Kirigami

import "../code/flagsets.js" as FlagSets

PlasmoidItem {
    id: root

    readonly property bool showLabel: Plasmoid.configuration.showLabel
    readonly property string flagSet: Plasmoid.configuration.flagSet

    preferredRepresentation: fullRepresentation
    toolTipMainText: Plasmoid.title
    toolTipSubText: "" /* set by fullRepresentation */

    // metadata.json names the icon as a file in the package, which only the
    // widget explorer and, since Plasma 6.7, the About page can find
    // (https://bugs.kde.org/show_bug.cgi?id=509896). The system tray's list of
    // entries needs an icon name or an absolute path.
    Plasmoid.icon: root.localPath("icons/flagpole.svg")

    readonly property bool inEmbeddedContainment: Plasmoid.containment.containmentType === PlasmaCore.Containment.CustomEmbedded

    // APIs that load icons by name or path do not accept URLs.
    function localPath(path: string): string {
        return decodeURIComponent(Qt.resolvedUrl("../" + path).toString().replace(/^file:\/\//, ""));
    }

    function flagFilePath(layout: string): string {
        const path = FlagSets.flagPath(root.flagSet, layout, Kirigami.Units.iconSizes.small);
        return path ? root.localPath(path) : "";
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
            anchors.fill: parent

            layout: switcher.layoutNames.shortName
            label: switcher.layoutNames.displayName || switcher.layoutNames.shortName
            flagSet: root.flagSet
            showLabel: root.showLabel
        }
    }
}
