import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io


st.set_page_config(layout="wide", page_title="Tableau de Bord des Ventes", page_icon="📊")


with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv("donnees_ventes_etudiants.csv", dtype=str)
    
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    
    numeric_cols = ['total', 'age', 'discount_amount', 'qty_ordered', 'price', 'value', 'Discount_Percent']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        else:
            st.warning(f"Colonne {col} non trouvée dans le dataset.")
    
    critical_cols = ['order_date'] + [col for col in numeric_cols if col in df.columns]
    df = df.dropna(subset=critical_cols)
    
    string_cols = ['Region', 'State', 'City', 'status', 'category', 'payment_method', 'full_name', 'Gender', 'County']
    for col in string_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
        else:
            st.warning(f"Colonne {col} non trouvée. Passage à l'étape suivante.")
    
    state_mapping = {
        'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'Californie',
        'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Floride', 'GA': 'Géorgie',
        'HI': 'Hawaï', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
        'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiane', 'ME': 'Maine', 'MD': 'Maryland',
        'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
        'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey',
        'NM': 'Nouveau-Mexique', 'NY': 'New York', 'NC': 'Caroline du Nord', 'ND': 'Dakota du Nord', 'OH': 'Ohio',
        'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvanie', 'RI': 'Rhode Island', 'SC': 'Caroline du Sud',
        'SD': 'Dakota du Sud', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
        'VA': 'Virginie', 'WA': 'Washington', 'WV': 'Virginie-Occidentale', 'WI': 'Wisconsin', 'WY': 'Wyoming'
    }
    if 'State' in df.columns:
        df['State'] = df['State'].str.upper().str.strip()
        df['State Complet'] = df['State'].map(state_mapping).fillna('Inconnu')
        df['State Complet'] = df['State Complet'].astype(str)
    else:
        st.error("Colonne 'State' non trouvée dans le dataset.")
        df['State Complet'] = 'Inconnu'
    
    state_code_mapping = {v: k for k, v in state_mapping.items()}
    df['State Code'] = df['State Complet'].map(state_code_mapping).fillna('XX')
    
    state_coords = {
        'Alabama': [32.806671, -86.791130], 'Alaska': [61.370716, -152.404419], 'Arizona': [33.729759, -111.431221],
        'Arkansas': [34.969704, -92.373123], 'Californie': [36.116203, -119.681564], 'Colorado': [39.059811, -105.311104],
        'Connecticut': [41.597782, -72.755371], 'Delaware': [39.318523, -75.507141], 'Floride': [27.766279, -81.686783],
        'Géorgie': [33.040619, -83.643074], 'Hawaï': [21.094318, -157.498337], 'Idaho': [44.240459, -114.478828],
        'Illinois': [40.349457, -88.986137], 'Indiana': [39.849426, -86.258278], 'Iowa': [42.011539, -93.210526],
        'Kansas': [38.526600, -96.726486], 'Kentucky': [37.668140, -84.670067], 'Louisiane': [31.169546, -91.867805],
        'Maine': [44.693947, -69.381927], 'Maryland': [39.063946, -76.802101], 'Massachusetts': [42.230171, -71.530106],
        'Michigan': [43.326618, -84.536095], 'Minnesota': [45.694454, -93.900192], 'Mississippi': [32.741646, -89.678696],
        'Missouri': [38.456085, -92.288368], 'Montana': [46.921925, -110.454353], 'Nebraska': [41.125370, -98.268082],
        'Nevada': [38.313515, -117.055374], 'New Hampshire': [43.452492, -71.563896], 'New Jersey': [40.298904, -74.521011],
        'Nouveau-Mexique': [34.840515, -106.248482], 'New York': [42.165726, -74.948051], 'Caroline du Nord': [35.630066, -79.806419],
        'Dakota du Nord': [47.528912, -99.784012], 'Ohio': [40.388783, -82.764915], 'Oklahoma': [35.565342, -96.928917],
        'Oregon': [44.572021, -122.070938], 'Pennsylvanie': [40.590752, -77.209755], 'Rhode Island': [41.680893, -71.511780],
        'Caroline du Sud': [33.856892, -80.945007], 'Dakota du Sud': [44.299782, -99.438828], 'Tennessee': [35.747845, -86.692345],
        'Texas': [31.054487, -97.563461], 'Utah': [40.150032, -111.862434], 'Vermont': [44.045876, -72.710686],
        'Virginie': [37.769337, -78.169968], 'Washington': [47.400902, -121.490494], 'Virginie-Occidentale': [38.491226, -80.954453],
        'Wisconsin': [44.268543, -89.616508], 'Wyoming': [42.755966, -107.302490], 'Inconnu': [0, 0]
    }
    df['Latitude'] = df['State Complet'].map(lambda x: state_coords.get(x, [0, 0])[0])
    df['Longitude'] = df['State Complet'].map(lambda x: state_coords.get(x, [0, 0])[1])
    df['Année'] = df['order_date'].dt.year
    
    return df, state_mapping

df, state_mapping = load_data()


theme = st.sidebar.selectbox("Thème", ["Clair", "Sombre"])
if theme == "Sombre":
    st.markdown('<style>.stApp {background-color: #2c2f33; color: #ffffff;}</style>', unsafe_allow_html=True)
    st.markdown('<style>.metric-container {background-color: #40444b; border: 2px solid #7289da; padding: 10px; border-radius: 5px; text-align: center; width: 100%;}</style>', unsafe_allow_html=True)
    st.markdown('<style>.stHeader {background-color: #7289da; padding: 10px; color: white; text-align: center; margin-bottom: 10px;}</style>', unsafe_allow_html=True)


st.markdown('<div class="stHeader">Sélectionner une Plage de Dates</div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
min_date = df['order_date'].min().date() if not df['order_date'].isna().all() else datetime(2025, 1, 1).date()
max_date = df['order_date'].max().date() if not df['order_date'].isna().all() else datetime.today().date()
with col1:
    start_date = st.date_input("Date de Début", min_value=min_date, max_value=max_date, value=min_date)
with col2:
    end_date = st.date_input("Date de Fin", min_value=min_date, max_value=max_date, value=max_date)


df_filtered = df[(df['order_date'].dt.date >= start_date) & (df['order_date'].dt.date <= end_date)].copy()


st.sidebar.header("Filtres")
regions = sorted(df_filtered['Region'].unique()) if 'Region' in df_filtered.columns else []
selected_regions = st.sidebar.multiselect("Région", regions)
min_total, max_total = st.sidebar.slider("Montant des Ventes", 0, int(df_filtered['total'].max()) if not df_filtered['total'].isna().all() else 1000, (0, int(df_filtered['total'].max())))
states = sorted(df_filtered[df_filtered['Region'].isin(selected_regions) & (df_filtered['total'].between(min_total, max_total))]['State Complet'].unique(), key=lambda x: str(x)) if 'Region' in df_filtered.columns else []
selected_states = st.sidebar.multiselect("État", states)
counties = sorted(df_filtered[df_filtered['State Complet'].isin(selected_states) & (df_filtered['total'].between(min_total, max_total))]['County'].unique()) if 'County' in df_filtered.columns else []
selected_counties = st.sidebar.multiselect("Comté", counties)
cities = sorted(df_filtered[df_filtered['County'].isin(selected_counties) & (df_filtered['total'].between(min_total, max_total))]['City'].unique()) if 'County' in df_filtered.columns else []
selected_cities = st.sidebar.multiselect("Ville", cities)

if st.sidebar.button("Réinitialiser Filtres"):
    selected_regions, min_total, max_total, selected_states, selected_counties, selected_cities = [], 0, int(df_filtered['total'].max()), [], [], []


if selected_regions:
    df_filtered = df_filtered[df_filtered['Region'].isin(selected_regions)].copy()
if min_total > 0 or max_total < int(df['total'].max()):
    df_filtered = df_filtered[df_filtered['total'].between(min_total, max_total)].copy()
if selected_states:
    df_filtered = df_filtered[df_filtered['State Complet'].isin(selected_states)].copy()
if selected_counties:
    df_filtered = df_filtered[df_filtered['County'].isin(selected_counties)].copy()
if selected_cities:
    df_filtered = df_filtered[df_filtered['City'].isin(selected_cities)].copy()


st.markdown('<div class="stHeader">Filtre d\'État des Commandes & KPI</div>', unsafe_allow_html=True)
col_status, col_category, col_kpi1, col_kpi2, col_kpi3, col_kpi4, col_kpi5 = st.columns([2, 2, 2, 2, 2, 2, 2])


st.markdown('<div class="kpi-container">', unsafe_allow_html=True)

with col_status:
    order_statuses = sorted(df_filtered['status'].unique()) if 'status' in df_filtered.columns else []
    selected_status = st.multiselect("État des Commandes", order_statuses, default=order_statuses if order_statuses else [])
    if selected_status:
        df_filtered = df_filtered[df_filtered['status'].isin(selected_status)].copy()
    else:
        df_filtered = df_filtered.copy()

with col_category:
    categories = sorted(df_filtered['category'].unique()) if 'category' in df_filtered.columns else []
    selected_categories = st.multiselect("Catégorie", categories, default=categories if categories else [])
    if selected_categories:
        df_filtered = df_filtered[df_filtered['category'].isin(selected_categories)].copy()
    else:
        df_filtered = df_filtered.copy()

with col_kpi1:
    total_sales = df_filtered['total'].sum()
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Ventes Totales", f"{total_sales:,.2f} $")
    st.markdown('</div>', unsafe_allow_html=True)

with col_kpi2:
    unique_customers = df_filtered['cust_id'].nunique()
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Clients Uniques", unique_customers)
    st.markdown('</div>', unsafe_allow_html=True)

with col_kpi3:
    total_orders = df_filtered['order_id'].nunique()
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Total Commandes", total_orders)
    st.markdown('</div>', unsafe_allow_html=True)

with col_kpi4:
    conversion_rate = (unique_customers / total_orders * 100) if total_orders else 0
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Taux de Conversion", f"{conversion_rate:.2f} %")
    st.markdown('</div>', unsafe_allow_html=True)

with col_kpi5:
    sales_growth = df_filtered.groupby('Année')['total'].sum().pct_change().iloc[-1] * 100 if len(df_filtered['Année'].unique()) > 1 else 0
    st.markdown('<div class="metric-container">', unsafe_allow_html=True)
    st.metric("Croissance Ventes", f"{sales_growth:.2f} %")
    st.markdown('</div>', unsafe_allow_html=True)


st.markdown('</div>', unsafe_allow_html=True)


st.markdown('<div class="stHeader">Visualisations des Ventes</div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    sales_by_category = df_filtered.groupby('category')['total'].sum().reset_index()
    fig_bar = px.bar(sales_by_category, x='category', y='total', title="Ventes Totales par Catégorie",
                     color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_bar.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    sales_by_region = df_filtered.groupby('Region')['total'].sum().reset_index()
    fig_pie = px.pie(sales_by_region, names='Region', values='total', title="Pourcentage des Ventes par Région",
                     color_discrete_sequence=px.colors.qualitative.Pastel, hole=0.6)
    fig_pie.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_pie, use_container_width=True)


st.markdown('<div class="stHeader">Ventes par Statut</div>', unsafe_allow_html=True)
col3, col4 = st.columns(2)
with col3:
    sales_by_status = df_filtered.groupby('status')['total'].sum().reset_index()
    fig_status_bar = px.bar(sales_by_status, x='status', y='total', title="Ventes par Statut",
                            color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_status_bar.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_status_bar, use_container_width=True)


with col4:
    heatmap_data = df_filtered.groupby(['Region', 'category'])['total'].sum().reset_index()
    fig_heatmap = px.density_heatmap(heatmap_data, x='Region', y='category', z='total', title="Heatmap Ventes (Région vs Catégorie)",
                                     color_continuous_scale=px.colors.sequential.Viridis)
    fig_heatmap.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

st.markdown('<div class="stHeader">Top 10 Clients</div>', unsafe_allow_html=True)
top_customers = df_filtered.groupby('full_name')['total'].sum().nlargest(10).reset_index()
fig_top_customers = px.bar(top_customers, x='full_name', y='total', title="Top 10 Clients",
                           color_discrete_sequence=px.colors.qualitative.Pastel)
fig_top_customers.update_layout(
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(size=12, color='#1a3c5e')
)
st.plotly_chart(fig_top_customers, use_container_width=True)


st.markdown('<div class="stHeader">Démographie des Clients</div>', unsafe_allow_html=True)
col5, col6 = st.columns(2)
with col5:
    fig_age = px.histogram(df_filtered, x='age', nbins=20, title="Distribution des Âges des Clients",
                           color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_age.add_hline(y=df_filtered['age'].mean(), line_dash="dash", line_color="red", annotation_text="Moyenne Âge")
    fig_age.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_age, use_container_width=True)

with col6:
    gender_counts = df_filtered['Gender'].value_counts().reset_index()
    gender_counts['Percentage'] = (gender_counts['count'] / gender_counts['count'].sum() * 100).round(2)
    fig_gender = px.bar(gender_counts, x='Gender', y='count', text='Percentage', title="Distribution des Genres des Clients",
                        color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_gender.update_traces(texttemplate='%{text}%', textposition='auto')
    fig_gender.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_gender, use_container_width=True)


st.markdown('<div class="stHeader">Tendance des Ventes</div>', unsafe_allow_html=True)
col7, col8 = st.columns(2)
with col7:
    df_filtered['Mois-Année'] = df_filtered['order_date'].dt.to_period('M').astype(str)
    sales_by_month = df_filtered.groupby('Mois-Année')['total'].sum().reset_index()
    fig_line = px.line(sales_by_month, x='Mois-Année', y='total', title="Ventes Totales par Mois",
                       color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_line.add_hline(y=sales_by_month['total'].mean(), line_dash="dash", line_color="red", annotation_text="Moyenne")
    fig_line.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e')
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col8:
   
    df_filtered['age_group'] = pd.cut(df_filtered['age'], bins=[0, 25, 35, 45, 55, 65, 100], labels=['<25', '25-35', '35-45', '45-55', '55-65', '65+'])
    fig_box = px.box(df_filtered, x='age_group', y='total', color='payment_method',
                     title="",
                     color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_box.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12, color='#1a3c5e'),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_box, use_container_width=True)


st.markdown('<div class="stHeader">Carte des Ventes par État</div>', unsafe_allow_html=True)
selected_region_for_map = st.selectbox("Zoom sur Région", ["Tous"] + sorted(df_filtered['Region'].unique()))
if selected_region_for_map != "Tous":
    df_filtered_map = df_filtered[df_filtered['Region'] == selected_region_for_map]
else:
    df_filtered_map = df_filtered
sales_by_state = df_filtered_map.groupby('State Complet').agg({'total': 'sum'}).reset_index()
sales_by_state['State Code'] = sales_by_state['State Complet'].map({v: k for k, v in state_mapping.items()}).fillna('XX')

fig_map = px.choropleth(
    sales_by_state,
    locations='State Code',
    locationmode="USA-states",
    color='total',
    color_continuous_scale=px.colors.sequential.Viridis,
    range_color=[0, sales_by_state['total'].max()],
    hover_name='State Complet',
    hover_data=['total'],
    title="Ventes Totales par État"
)
fig_map.update_layout(
    geo=dict(scope='usa', projection_scale=1.5 if selected_region_for_map != "Tous" else 1.0),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(size=12, color='#1a3c5e')
)
st.plotly_chart(fig_map, use_container_width=True)


if total_sales < 1000:
    st.warning("Attention : Ventes totales inférieures à 1000 $ !")
elif total_sales > 5000:
    st.success("Félicitations : Ventes totales dépassent 5000 $ !")

low_sales_state = sales_by_state.loc[sales_by_state['total'].idxmin(), 'State Complet'] if not sales_by_state.empty else "Inconnu"
if low_sales_state != "Inconnu":
    st.info(f"Insight : Les ventes sont les plus faibles dans l'état de {low_sales_state}.")
else:
    st.info("Insight : Données de ventes par état non disponibles.")