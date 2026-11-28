from pathlib import Path
import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'outputs'/'figures'
REP=ROOT/'outputs'/'reports'
st.set_page_config(page_title='Syria Green Watch',page_icon='🌿',layout='wide')
st.title('🌿 Syria Green Watch')
st.caption('SYRIA FROM SPACE · Open Earth Observation Initiative')
st.markdown('### Reading Syria’s winter green pulse')
st.write('A reproducible satellite-based record of seasonal vegetation conditions and rainfall across Syria, using open datasets and pixel-level quality screening.')
metrics_path=REP/'national_winter_metrics.csv'
if metrics_path.exists():
    df=pd.read_csv(metrics_path)
    c1,c2,c3,c4=st.columns(4)
    c1.metric('Winter seasons',len(df))
    c2.metric('Mean NDVI',f"{df.ndvi_mean.mean():.3f}")
    c3.metric('Latest winter',str(df.season.iloc[-1]))
    c4.metric('Latest valid pixels',f"{df.valid_pixel_pct.iloc[-1]:.1f}%")
    tab1,tab2,tab3=st.tabs(['Time series','Spatial atlas','Data & quality'])
    with tab1:
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=df.season,y=df.ndvi_mean,name='Mean winter NDVI',mode='lines+markers',line=dict(width=3)))
        if 'chirps_mean_oct_apr_mm' in df:
            fig.add_trace(go.Bar(x=df.season,y=df.chirps_mean_oct_apr_mm,name='CHIRPS Oct–Apr (mm)',yaxis='y2',opacity=.28))
        fig.update_layout(height=480,template='plotly_white',xaxis_title='Winter season',yaxis_title='Mean NDVI',yaxis2=dict(title='Rainfall (mm)',overlaying='y',side='right'),legend=dict(orientation='h',y=1.12),margin=dict(t=40,b=70))
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(df,use_container_width=True)
        st.download_button('Download seasonal metrics CSV',df.to_csv(index=False).encode(),file_name='syria_green_watch_metrics.csv',mime='text/csv')
    with tab2:
        atlas=FIG/'syria_green_watch_atlas.png'
        gif=FIG/'syria_green_pulse_2001_2025.gif'
        if atlas.exists(): st.image(str(atlas),caption='Syria Green Watch — national spatial atlas',use_container_width=True)
        else: st.info('The spatial atlas will appear when seasonal rasters finish processing.')
        if gif.exists(): st.image(str(gif),caption='Winter NDVI sequence, 2001–2025')
    with tab3:
        st.markdown('**Vegetation:** MODIS Terra MOD13Q1.061, 16-day NDVI at 250 m nominal resolution. Conservative DetailedQA screening excludes poor-quality VI, water, snow and shadow.')
        st.markdown('**Rainfall:** CHIRPS v3 monthly precipitation at 0.05°. October–April total is used as contextual rainfall, not as a local gauge observation.')
        st.markdown('**Boundary:** generalized Natural Earth country boundary; not a legal or cadastral boundary.')
        st.markdown('**Interpretation:** NDVI is not crop yield or direct biomass. Rainfall correlation is descriptive, not causal.')
else:
    st.info('The processing pipeline is running. The dashboard will populate automatically when national seasonal products are built.')
st.divider()
st.caption('Open-data-only workflow · No commercial imagery · Raw/processed rasters remain local and can be rebuilt from the documented scripts.')
