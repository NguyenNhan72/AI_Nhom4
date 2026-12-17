import streamlit as st

from prediction_form import CATEGORY_LABELS, MODELS, ROOM_LABELS, read_options, validate
from ui_t57 import card, heading, note, row

heading("Dự đoán giá", "Nhập thông tin căn nhà để kiểm tra dữ liệu trước khi ước tính giá.")
options, rooms, problem = read_options()
values = {}
messages = {}

left, right = st.columns([1.15, 1], gap="medium")
with left, st.container(key="sg-prediction"):
    st.html('<h2>Thông tin bất động sản</h2>')
    if problem:
        st.info(problem)

    for column, (name, label) in zip(st.columns(2), CATEGORY_LABELS.items()):
        with column:
            values[name] = st.selectbox(
                label, options.get(name, []), index=None, key=f"house_{name}",
                placeholder="Chờ dữ liệu" if problem else "Chọn trong danh sách",
                disabled=bool(problem),
            )
            messages[name] = st.empty()

    # Kiểm tra số âm trong validate: min_value có thể giữ lại giá trị hợp lệ cũ.
    values["area"] = st.number_input(
        "Diện tích (m²)", value=None, step=0.1,
        placeholder="Nhập diện tích lớn hơn 0", key="house_area",
    )
    messages["area"] = st.empty()

    if rooms:
        for column, name in zip(st.columns(len(rooms)), rooms):
            with column:
                number = st.number_input(
                    ROOM_LABELS[name], value=None, step=1.0, format="%g",
                    placeholder="Số phòng", key=f"house_{name}",
                )
                values[name] = int(number) if isinstance(number, float) and number.is_integer() else number
                messages[name] = st.empty()

    values["model"] = st.selectbox(
        "Mô hình dự đoán", MODELS, index=None,
        placeholder="Chọn mô hình", key="house_model",
    )
    messages["model"] = st.empty()

    checked = st.button(
        "Kiểm tra diện tích" if problem else "Kiểm tra thông tin",
        type="primary", width="stretch",
    )
    if checked:
        errors = validate(values, options, rooms)
        for name, slot in messages.items():
            if name in errors and (not problem or name == "area"):
                slot.error(errors[name])
        if problem and "area" not in errors:
            st.info("Diện tích hợp lệ. Chưa thể xác nhận toàn bộ thông tin.")
        elif not errors:
            st.success("Thông tin hợp lệ. Chưa thực hiện dự đoán.")

with right:
    result = """
        <strong>— tỷ đồng</strong>
        <div class="sg-line">Đơn giá <b>— triệu đồng/m²</b></div>
        <div class="sg-line">Mô hình <b>—</b></div>
        <p>Kết quả chỉ mang tính tham khảo.</p>
    """
    row(card("Giá dự đoán", result, dark=True))
    note("Bạn có thể đổi mô hình mà vẫn giữ thông tin đã nhập. Giá sẽ hiển thị sau khi kết nối mô hình.")
