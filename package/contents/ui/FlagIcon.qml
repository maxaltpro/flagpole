/*
 * SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

import QtQuick

import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.workspace.components as WorkspaceComponents

import "../code/flagsets.js" as FlagSets

/*
 * What the widget shows for an XKB layout: its vector flag from one of the
 * bundled flag sets, optionally with its label in a badge over the corner, or
 * the label alone when the set has no flag for the layout.
 *
 * The flag is a plain Image rather than Kirigami.Icon: Kirigami.Icon reports
 * itself valid even when the file is missing, and could tint the flag. It sits
 * in an Item so that the size of the loaded file, which picks the file for a
 * set with fixed sizes, never feeds back into the size of the flag.
 */
Item {
    id: root

    /* XKB layout name, e.g. "us" */
    property string layout
    /* Flag set id, see flagsets.js */
    property string flagSet: FlagSets.defaultSetId
    /* The layout's short label, e.g. "us" */
    property string label
    /* Whether to show the label over the flag */
    property bool showLabel

    readonly property bool hasFlag: image.status === Image.Ready

    /*
     * A set drawn for fixed icon sizes is shown at a standard icon size,
     * unscaled and centered on whole pixels, as Kirigami.Icon shows icons.
     */
    readonly property bool fixedSizes: FlagSets.hasSizes(flagSet)
    readonly property int iconSize: Kirigami.Units.iconSizes.roundedIconSize(Math.min(width, height))

    Image {
        id: image

        anchors.fill: parent

        source: {
            const path = FlagSets.flagPath(root.flagSet, root.layout, root.iconSize);
            return path ? Qt.resolvedUrl("../" + path) : "";
        }
        /* Render the vector image at the displayed size, so it stays sharp. */
        sourceSize: root.fixedSizes ? Qt.size(root.iconSize, root.iconSize) : Qt.size(root.width, root.height)
        fillMode: root.fixedSizes ? Image.Pad : Image.PreserveAspectFit
    }

    WorkspaceComponents.BadgeOverlay {
        id: badge

        /*
         * The badge sits in the corner of the square icon, as in the built-in
         * widget, rather than of the flag, which leaves room around it, or of
         * the whole item: that way it covers less of the flag.
         */
        readonly property real iconBox: root.fixedSizes ? root.iconSize : Math.min(root.width, root.height)
        x: Math.round((root.width + iconBox) / 2 - width)
        y: Math.round((root.height + iconBox) / 2 - height)
        visible: root.showLabel && root.hasFlag
        text: root.label
        icon: image

        /*
         * Since Plasma 6.7, BadgeOverlay has no padding, to save space; a
         * little keeps the text off the badge's rounded ends. The built-in
         * widget's padding of smallSpacing would make the badge as wide as a
         * small flag. Earlier versions pad the text themselves and have no
         * padding property, so setting it in a binding would fail to load the
         * widget.
         */
        Component.onCompleted: {
            if (badge.horizontalPadding !== undefined) {
                badge.horizontalPadding = Kirigami.Units.smallSpacing / 2;
            }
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
