    /* Only the static tower entrance needs an updated mapView. Keep the
     * object positions and warps of existing saves, including the landing. */
    cmp r1, #35
    bne other_rooms
    cmp r2, #88
    beq refresh
    b original
other_rooms:
