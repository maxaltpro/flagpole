// SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
// SPDX-License-Identifier: GPL-3.0-or-later

import QtQuick

import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.workspace.components as WorkspaceComponents

import "../code/flagsets.js" as FlagSets

Item {
    id: root

    property string layout
    property string flagSet: FlagSets.defaultSetId
    property string label
    property bool showLabel

    readonly property bool hasFlag: image.status === Image.Ready

    // A set drawn for fixed icon sizes is shown at a standard icon size,
    // unscaled and centered on whole pixels, as Kirigami.Icon shows icons.
    readonly property bool fixedSizes: FlagSets.hasSizes(flagSet)
    readonly property int iconSize: Kirigami.Units.iconSizes.roundedIconSize(Math.min(width, height))

    // This is not a Kirigami.Icon, which reports itself valid even when the file
    // is missing, and could tint the flag. It fills the Item so that the size of
    // the loaded file never feeds back into the choice of the file, which depends
    // on the size in a set with fixed sizes.
    Image {
        id: image

        anchors.fill: parent

        source: {
            const path = FlagSets.flagPath(root.flagSet, root.layout, root.iconSize);
            return path ? Qt.resolvedUrl("../" + path) : "";
        }
        // Rendering at the displayed size keeps the vector image sharp.
        sourceSize: root.fixedSizes ? Qt.size(root.iconSize, root.iconSize) : Qt.size(root.width, root.height)
        fillMode: root.fixedSizes ? Image.Pad : Image.PreserveAspectFit
    }

    WorkspaceComponents.BadgeOverlay {
        id: badge

        // The badge sits in the corner of the square icon, as in the built-in
        // widget, rather than of the flag, which leaves room around it, or of
        // the whole item: that way it covers less of the flag.
        readonly property real iconBox: root.fixedSizes ? root.iconSize : Math.min(root.width, root.height)
        x: Math.round((root.width + iconBox) / 2 - width)
        y: Math.round((root.height + iconBox) / 2 - height)
        visible: root.showLabel && root.hasFlag
        text: root.label
        icon: image

        // Since Plasma 6.7, BadgeOverlay has no padding, to save space; a little
        // keeps the text off the badge's rounded ends. The built-in widget's
        // padding of smallSpacing would make the badge as wide as a small flag.
        // In Plasma 6.6 it pads the text itself and has no padding property, so
        // setting the property in a binding would fail to load the widget.
        Component.onCompleted: {
            // qmllint disable missing-property
            if (badge.horizontalPadding !== undefined) {
                badge.horizontalPadding = Kirigami.Units.smallSpacing / 2;
            }
            // qmllint enable missing-property
        }
    }

    PlasmaComponents3.Label {
        anchors.centerIn: parent
        width: Math.min(root.width, root.height)
        height: width

        visible: !root.hasFlag

        font.pointSize: height || Kirigami.Theme.defaultFont.pointSize
        fontSizeMode: Text.Fit
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        text: root.label
        textFormat: Text.PlainText
    }
}
