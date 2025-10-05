import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
from PIL import Image

# Page setup
st.set_page_config(page_title="qPCR Studio", layout="wide")

# Custom CSS for styling
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #ffffff, #f0f8ff);
    }

    /* File uploader hover effect */
    .stFileUploader div div div div {
        transition: all 0.3s ease-in-out;
        border: 2px dashed #4a90e2;
        border-radius: 12px;
        background-color: #ffffff;
    }
    .stFileUploader div div div div:hover {
        background-color: #e0ecff;
        border-color: #1e70bf;
        transform: scale(1.02);
        box-shadow: 0px 6px 15px rgba(0,0,0,0.1);
    }

    /* Icon hover effect */
    .qpcr-icon {
        transition: all 0.3s ease-in-out;
        cursor: pointer;
    }
    .qpcr-icon:hover {
        transform: scale(1.1);
        filter: brightness(1.2);
        box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
        border-radius: 50%;
    }

    /* Titles */
    h1, h2, h3 {
        color: #0f3460;
        font-family: 'Segoe UI', sans-serif;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Load and display icon with hover effect
icon = Image.open("qpcr_icon.png")
col1, col2 = st.columns([1, 5])
with col1:
    # use_container_width replaces the deprecated use_column_width
    st.image(icon, width=100, output_format="PNG", caption="", use_container_width=False)
    st.markdown("<div class='qpcr-icon'></div>", unsafe_allow_html=True)
with col2:
    st.title("qPCR Studio")
    st.markdown(" An **interactive tool** for qPCR data analysis using the standard **2^-ΔΔCt method**.")

# File upload
uploaded_file = st.file_uploader("📂 Upload your qPCR CSV file", type="csv")

if uploaded_file:
    # Read and preview raw data
    df_raw = pd.read_csv(uploaded_file, sep=';')
    st.success(" Data uploaded successfully.")
    st.write(" Raw Data Preview", df_raw)

    # Pivot to wide format
    df_wide = df_raw.pivot(index='Sample', columns='Gene', values='Ct').reset_index()

    # Gene selection
    gene_list = [gene for gene in df_wide.columns if gene != 'Sample']
    target_gene = st.selectbox(" Select Target Gene", gene_list)
    reference_gene = st.selectbox(" Select Reference Gene", gene_list)

    if target_gene and reference_gene and target_gene != reference_gene:
        # Step 1: ΔCt
        df_wide['DeltaCt'] = df_wide[target_gene] - df_wide[reference_gene]

        # Step 2: Choose calibrator
        calibrator_sample = st.selectbox(" Select Calibrator Sample (Control)", df_wide['Sample'].unique())
        calibrator_value = df_wide.loc[df_wide['Sample'] == calibrator_sample, 'DeltaCt'].values[0]

        # Step 3: ΔΔCt
        df_wide['DeltaDeltaCt'] = df_wide['DeltaCt'] - calibrator_value

        # Step 4: Fold Change
        df_wide['FoldChange'] = 2 ** (-df_wide['DeltaDeltaCt'])

        # Results table
        st.subheader(" Calculated Results")
        st.dataframe(df_wide[['Sample', target_gene, reference_gene, 'DeltaCt', 'DeltaDeltaCt', 'FoldChange']])

        # Fold Change Plot
        st.subheader(" Fold Change Plot")
        fig1 = px.bar(
            df_wide,
            x="Sample",
            y="FoldChange",
            color="FoldChange",
            color_continuous_scale="Viridis",
            title=f"Fold Change of {target_gene} normalized to {reference_gene}",
            labels={"FoldChange": "Fold Change"},
            height=500
        )
        st.plotly_chart(fig1, use_container_width=True)

        # Ct Values Plot
        st.subheader(" Ct Values Plot")
        fig2 = px.line(
            df_wide,
            x="Sample",
            y=[target_gene, reference_gene],
            markers=True,
            title="Gene Expression (Ct values)",
            labels={"value": "Ct Value", "variable": "Gene"},
            height=500
        )
        st.plotly_chart(fig2, use_container_width=True)

        # ΔΔCt Plot
        st.subheader(" ΔΔCt Plot")
        fig3 = px.bar(
            df_wide,
            x="Sample",
            y="DeltaDeltaCt",
            title="ΔΔCt per Sample",
            labels={"DeltaDeltaCt": "ΔΔCt"},
            height=500,
            color="DeltaDeltaCt",
            color_continuous_scale="RdBu"
        )
        st.plotly_chart(fig3, use_container_width=True)

        # Heatmap of Ct values
        st.subheader(" Heatmap of Gene Expression")
        df_heatmap = df_raw.pivot(index="Sample", columns="Gene", values="Ct")
        fig4 = ff.create_annotated_heatmap(
            z=df_heatmap.values,
            x=list(df_heatmap.columns),
            y=list(df_heatmap.index),
            colorscale="Blues",
            showscale=True
        )
        fig4.update_layout(height=600, title="Heatmap of Ct Values")
        st.plotly_chart(fig4, use_container_width=True)
        with st.expander("Show Statistical Summary (Optional)"): st.subheader("Statistical Summary"); stats = df_wide[['DeltaCt', 'DeltaDeltaCt', 'FoldChange']].describe().T; st.dataframe(stats)
        st.success(" Analysis completed successfully.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='
        text-align: center;
        font-size: 14px;
        margin-top: 20px;
        color: #333;
    '>
        Developed with by <strong>Saaed ElSayed</strong><br>
        📧 <a href='mailto:saaedbon@gmail.com'>saaedbon@gmail.com</a>
    </div>
    """,
    unsafe_allow_html=True
)

