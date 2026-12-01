/*
 * SPDX-FileCopyrightText: 2026 Maxim Altoukhov <dev@maxalt.pro>
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

import QtQuick

import org.kde.kirigami as Kirigami
import org.kde.plasma.workspace.components as WorkspaceComponents

import "../code/flagsets.js" as FlagSets

/*
 * Vector flag for an XKB layout, taken from one of the bundled flag sets.
 * `valid` is false when the set has no flag for the layout.
 *
 * This is a plain Image rather than Kirigami.Icon: Kirigami.Icon reports
 * itself valid even when the file is missing, and could tint the flag.
 */
Image {
    id: root

    /* XKB layout name, e.g. "us" */
    property string layout
    /* Flag set id, see flagsets.js */
    property string flagSet: FlagSets.defaultSetId
    /* Text shown in a badge over the flag's corner, if any */
    property string badgeText

    readonly property bool valid: status === Image.Ready

    source: {
        const path = FlagSets.flagPath(flagSet, layout);
        return path ? Qt.resolvedUrl("../" + path) : "";
    }
    /* Render the vector image at the displayed size, so it stays sharp. */
    sourceSize: Qt.size(width, height)
    fillMode: Image.PreserveAspectFit

    WorkspaceComponents.BadgeOverlay {
        /* The badge sits on the visible flag, not on the whole item. */
        x: (root.width + root.paintedWidth) / 2 - width
        y: (root.height + root.paintedHeight) / 2 - height
        /*
         * BadgeOverlay is set really tight to save space;
         * undo that for legibility (like the built-in widget does).
         */
        horizontalPadding: Kirigami.Units.smallSpacing

        visible: root.badgeText !== ""
        text: root.badgeText
        icon: root
    }
}
