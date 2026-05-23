import streamlit as st
from neo4j import GraphDatabase
import utilities
import random
import pandas as pd  # Cần thư viện này để xử lý dữ liệu vẽ biểu đồ

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="ARTC Supply Chain Disruption Assessment", layout="wide")

# --- KẾT NỐI NEO4J ---
# Lưu ý: Đảm bảo Neo4j Desktop/Aura của bạn đang chạy
URI = "bolt://localhost:7687" 
USERNAME = "neo4j"
PASSWORD = "1234567@"  # Mật khẩu của bạn

# Tạo driver kết nối
try:
    driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))
    # Test kết nối nhanh
    driver.verify_connectivity()
except Exception as e:
    st.error(f"❌ Không thể kết nối Neo4j. Vui lòng kiểm tra lại URI và Mật khẩu. Lỗi: {e}")
    st.stop()

# --- LẤY DỮ LIỆU ĐẦU VÀO ---
# Lấy danh sách các sự kiện rủi ro từ Database
query = "MATCH (n) WHERE n.type = \"disruption_event_news\" RETURN n.name AS name;"
node_names = utilities.query_neo4j(driver, query)

disruption_events = []
if node_names:
    for node_name in node_names:
        disruption_events.append(node_name["name"])
else:
    st.warning("Không tìm thấy sự kiện nào trong Database (Check node type 'disruption_event_news').")

# --- GIAO DIỆN NGƯỜI DÙNG (UI) ---

st.title("📦 Supply Chain Disruption Assessment")

col1, col2 = st.columns(2)

with col1:
    disruption_event = st.selectbox("Sự kiện gì đã xảy ra? (What happened?)", disruption_events)

with col2:
    severity_level = st.selectbox("Mức độ nghiêm trọng? (How bad is it?)", ["Low", "Medium", "High"])

# Logic quy đổi mức độ sang xác suất ban đầu
if severity_level == "Low":
    prob = 0.3
elif severity_level == "Medium":
    prob = 0.6
else:
    prob = 0.9

# --- QUẢN LÝ SESSION STATE (LƯU TRẠNG THÁI) ---
# Khởi tạo các biến để giữ màn hình không bị mất khi reload
if "show_impact_analysis" not in st.session_state:
    st.session_state["show_impact_analysis"] = False

if "impact_nodes" not in st.session_state:
    st.session_state["impact_nodes"] = {}

if "all_solutions" not in st.session_state:
    st.session_state["all_solutions"] = {}

# --- NÚT BẤM PHÂN TÍCH ---
if st.button("Impact Analysis (Phân tích Tác động)", type="primary"):
    # 1. Bật trạng thái hiển thị
    st.session_state["show_impact_analysis"] = True

    # 2. Tìm các node chịu tác động và xác suất lan truyền
    # Kết quả dạng: {'node_name1': prob1, 'node_name2': prob2}
    with st.spinner('Đang tính toán lan truyền rủi ro...'):
        st.session_state["impact_nodes"] = utilities.propagate_probability(driver, disruption_event, prob)
    
    # 3. Tìm giải pháp ứng phó cho từng node tác động
    # Kết quả dạng: {'node_name1': [('solutionA', effA), ...]}
    with st.spinner('Đang tìm kiếm giải pháp khắc phục...'):
        st.session_state["all_solutions"] = utilities.find_all_solutions(driver, st.session_state["impact_nodes"])

# --- HIỂN THỊ KẾT QUẢ VÀ BIỂU ĐỒ ---
if st.session_state["show_impact_analysis"]:
    impact_nodes = st.session_state["impact_nodes"]
    all_solutions = st.session_state["all_solutions"]

    st.divider()
    
    # === PHẦN 1: DASHBOARD TỔNG QUAN (BIỂU ĐỒ) ===
    st.header("📊 Dashboard Phân Tích")
    
    if impact_nodes:
        # Chuyển đổi dữ liệu sang Pandas DataFrame để vẽ biểu đồ
        chart_data = pd.DataFrame(
            list(impact_nodes.items()), 
            columns=['Tác Động (Impact Event)', 'Xác Suất (Probability)']
        ).set_index('Tác Động (Impact Event)')
        
        st.subheader("Tổng quan mức độ rủi ro lan truyền")
        # Vẽ biểu đồ cột (Bar Chart) - Màu đỏ thể hiện cảnh báo
        st.bar_chart(chart_data, color="#FF4B4B")
    else:
        st.info("Không tìm thấy tác động lan truyền nào (hoặc xác suất quá thấp).")

    # === PHẦN 2: CHI TIẾT TỪNG TÁC ĐỘNG ===
    st.subheader("Chi tiết Tác động & Giải pháp")
    
    for node_name, probability in impact_nodes.items():
        # Lấy thông tin loại node (Ví dụ: Factory, Supplier...)
        disruption_type = utilities.get_node_types(driver, node_name)
        # Random severity để demo (vì logic này chưa có trong hàm propagate)
        severity_mock = random.choice(["High", "Medium", "Low"]) 

        # Dùng Expander để giao diện gọn gàng hơn
        with st.expander(f"⚠️ {node_name.replace('_', ' ').title()} (Xác suất: {probability:.2f})", expanded=True):
            
            c1, c2 = st.columns([1, 2])
            
            with c1:
                st.markdown(f"**Loại:** {disruption_type}")
                st.markdown(f"**Mức độ:** {severity_mock}")
                
                # Nút xem giải pháp riêng cho từng node
                btn_key = f"btn_{node_name}"
                if st.button(f"Xem giải pháp khắc phục", key=btn_key):
                    # Toggle trạng thái hiển thị giải pháp
                    st.session_state[f"show_solutions_{node_name}"] = not st.session_state.get(f"show_solutions_{node_name}", False)

            with c2:
                # Nếu người dùng bấm nút xem giải pháp
                if st.session_state.get(f"show_solutions_{node_name}", False):
                    solutions = sorted(all_solutions.get(node_name, []), key=lambda x: x[1], reverse=True)
                    
                    if solutions:
                        st.markdown("##### 🛠️ Biểu đồ hiệu quả giải pháp:")
                        
                        # Tạo DataFrame cho giải pháp
                        sol_df = pd.DataFrame(solutions, columns=['Giải pháp', 'Hiệu quả']).set_index('Giải pháp')
                        
                        # Vẽ biểu đồ ngang cho giải pháp - Màu xanh lá thể hiện sự an toàn
                        st.bar_chart(sol_df, color="#00CC96")
                        
                        # Hiện text chi tiết bên dưới
                        with st.expander("Xem số liệu chi tiết"):
                            for sol_name, sol_prob in solutions:
                                st.write(f"- **{sol_name.replace('_', ' ').title()}**: {sol_prob:.3f}")
                    else:
                        st.warning("Chưa tìm thấy giải pháp nào trong Knowledge Graph.")