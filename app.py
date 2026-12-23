
    df_visible = df_visible.reset_index(drop=True)

    st.dataframe(
        estilizar_tabla_alertas(df_visible[["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado"]]),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Consultar el texto original completo de cada alerta"):
        for numero, (_, alerta) in enumerate(df_visible.iterrows(), start=1):
            st.markdown(f"**{numero}. {alerta['Tipo']} · {alerta['Fármacos']}**")
            st.caption(f"Motivo: {alerta['Motivo']}")
            st.write(alerta["Detalle"] or "No se ha conservado detalle adicional.")
            if numero < len(df_visible):
                st.divider()

    csv_bytes = df_visible[["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"]].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Descargar CSV de la vista actual",
        data=csv_bytes,
        file_name=f"alertas_{usuario['username'].lower()}.csv",
        mime="text/csv",
    )

st.divider()
st.subheader("🗂️ Tandas guardadas")

tandas_visibles = obtener_tandas_visibles(usuario)
if not tandas_visibles:
    st.info("Aún no hay tandas guardadas.")
else:
    for t in tandas_visibles:
        cant = len(t["df"]) if isinstance(t.get("df"), pd.DataFrame) else 0
        cab = f"**{t['nombre']}** · {t['fecha_hora']} · {cant} alertas"
        if es_admin:
            cab += f" · *{t.get('nombre_propietario', t.get('propietario', ''))}*"
        c1, c2, c3 = st.columns([6, 1.5, 1.5])
        with c1:
            st.markdown(cab)
        with c2:
            if st.button("Cargar", key=f"cargar_{t['id']}", use_container_width=True):
                st.session_state.df_actual = t["df"].copy()
                st.session_state.tanda_activa_nombre = t["nombre"]
                st.session_state.tanda_activa_id = t["id"]
                st.rerun()
        with c3:
            if st.button("Borrar", key=f"borrar_{t['id']}", use_container_width=True):
                st.session_state.tandas_guardadas = [
                    x for x in st.session_state.tandas_guardadas if x["id"] != t["id"]
                ]
                guardar_tandas_disco(st.session_state.tandas_guardadas)
                if st.session_state.tanda_activa_id == t["id"]:
                    st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
                    st.session_state.tanda_activa_nombre = ""
                    st.session_state.tanda_activa_id = None
                st.rerun()
