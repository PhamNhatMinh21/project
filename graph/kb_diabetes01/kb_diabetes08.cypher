// kb_diabetes08.cypher | Neo4j 5+ | UTF-8

CALL {
UNWIND [
  {id: "3e79c3dbb36f8339e92c49a418d36f8a", name: "HbA1c"}
] AS row
MERGE (n:DiagnosticTest {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "16c8ec6c83295ad0d3d43135c3afaa05", name: "Đái tháo đường"}
] AS row
MERGE (n:Disease {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "7fd09ca04d1bd9a452ef3c86c649f4ad", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "3e79c3dbb36f8339e92c49a418d36f8a", evidence_ids: ["e82655d5e729638a7e64664d5fe2d84f"], evidence_texts: ["Xét nghiệm HbA1c có thể được dùng với mục đích chẩn đoán và sàng lọc trong khám sức khỏe định kỳ hoặc nghi ngờ mắc đái tháo đường vì bệnh nhân có các dấu hiệu của tăng nồng độ glucose máu như:"], evidence_source_urls: ["https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi"], evidence_sections: ["2. Xét nghiệm HbA1c nên được thực hiện khi nào?"], evidence_populations: ["general"], evidence_uncertain: [true], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_CHAN_DOAN_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "6df9822ba71a15375265e43065f6773a", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "3e79c3dbb36f8339e92c49a418d36f8a", evidence_ids: ["972902ff4cbd2f4264c21ee24e9fea93", "b78515dae90940470ea05af6f9082e6c"], evidence_texts: ["Xét nghiệm HbA1c có thể được dùng với mục đích chẩn đoán và sàng lọc trong khám sức khỏe định kỳ hoặc nghi ngờ mắc đái tháo đường vì bệnh nhân có các dấu hiệu của tăng nồng độ glucose máu như:", "Xét nghiệm HbA1c là một trong những xét nghiệm được thực hiện trong Gói sàng lọc tim mạch và tiểu đường tại bệnh viện Đa khoa Quốc tế Vinmec."], evidence_source_urls: ["https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi"], evidence_sections: ["2. Xét nghiệm HbA1c nên được thực hiện khi nào?", "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau"], evidence_populations: ["general", "general"], evidence_uncertain: [true, false], evidence_conditional: [false, false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_TAM_SOAT_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "b5329ad785ba2710732d5c4ab952b941", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "3e79c3dbb36f8339e92c49a418d36f8a", evidence_ids: ["9d30238038d8178c1a293e0ee5922c96", "481430ded16ae44a8c96d4517befce1e"], evidence_texts: ["Xét nghiệm HbA1C đóng vai trò quan trọng trong chẩn đoán sớm, theo dõi hiệu quả điều trị và tiên lượng bệnh đái tháo đường.", "Chỉ định thực hiện xét nghiệm HbA1c sẽ tùy thuộc vào loại đái tháo đường, khả năng kiểm soát đường huyết của bệnh nhân nhưng được khuyến cáo tiến hành 2-4 lần mỗi năm."], evidence_source_urls: ["https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi"], evidence_sections: ["Mở đầu", "2. Xét nghiệm HbA1c nên được thực hiện khi nào?"], evidence_populations: ["general", "general"], evidence_uncertain: [false, false], evidence_conditional: [false, true]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_THEO_DOI_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "1d599b16b4ad020a8d4c4ae80807b748", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "Mở đầu", text: "Bài viết được tư vấn chuyên môn bởi bác sĩ xét nghiệm Hóa sinh - Khoa Xét nghiệm - Bệnh viện Đa khoa Quốc tế Vinmec Hạ Long", block_index: 0},
  {id: "0c54bac21bfcd55a7fc4473971ad9bfb", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "Mở đầu", text: "Đái tháo đường, kể cả đái tháo đường thai kỳ đang ngày càng trở nên phổ biến trong cộng đồng. Đái tháo đường lâu ngày sẽ dẫn tới nhiều biến chứng gây nguy hại cho cơ thể đặc biệt là ở tim, thận, mắt và thần kinh. Vì vậy chẩn đoán sớm Đái tháo đường có ý nghĩa đặc biệt trong việc phòng ngừa biến chứng. Xét nghiệm HbA1C đóng vai trò quan trọng trong chẩn đoán sớm, theo dõi hiệu quả điều trị và tiên lượng bệnh đái tháo đường.", block_index: 1},
  {id: "bf6ad09b9860768c995647f6986aa102", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "1. Bản chất của xét nghiệm xét nghiệm HbA1c", text: "Xét nghiệm HbA1c là xét nghiệm máu dùng để kiểm tra lượng glucose gắn với hemoglobin trong các tế bào hồng cầu. Người mắc đái tháo đường hoặc các bệnh làm tăng lượng đường trong máu sẽ có lượng glucose gắn với hemoglobin nhiều hơn.", block_index: 2},
  {id: "6fe7d039c0dedd0032ab9593a7b1e913", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "1. Bản chất của xét nghiệm xét nghiệm HbA1c", text: "Bản chất của xét nghiệm HbA1c chính là xác định nồng độ phần trăm hemoglobin bị glycosyl trong tổng số hemoglobin để đánh giá nồng độ glucose trong máu trong khoảng thời gian 2-4 tháng trước đó", block_index: 3},
  {id: "b0f87751ca4333de18dc5a84b93c152e", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "2. Xét nghiệm HbA1c nên được thực hiện khi nào?", text: "Chỉ định thực hiện xét nghiệm HbA1c sẽ tùy thuộc vào loại đái tháo đường, khả năng kiểm soát đường huyết của bệnh nhân nhưng được khuyến cáo tiến hành 2-4 lần mỗi năm. Khi lần đầu chẩn đoán đái tháo đường thì những lần xét nghiệm tiếp theo có thể thường xuyên hơn nếu bác sĩ thấy khả năng kiểm soát đường huyết của bệnh nhân không tốt. Xét nghiệm HbA1c có thể được dùng với mục đích chẩn đoán và sàng lọc trong khám sức khỏe định kỳ hoặc nghi ngờ mắc đái tháo đường vì bệnh nhân có các dấu hiệu của tăng nồng độ glucose máu như:", block_index: 4},
  {id: "ebe13cd8a9bda54c43710e4430afc7dd", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "2. Xét nghiệm HbA1c nên được thực hiện khi nào?", text: "Khát nước, tiểu nhiều", block_index: 5},
  {id: "b3ab195e63fc9a5982890716aa7f7eb2", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "2. Xét nghiệm HbA1c nên được thực hiện khi nào?", text: "Mệt mỏi, mờ mắt", block_index: 6},
  {id: "9cba94494709d5f9101e4381ba4b29c0", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "2. Xét nghiệm HbA1c nên được thực hiện khi nào?", text: "Nhiễm trùng lâu lành", block_index: 7},
  {id: "de82f208f72482c4aee0dba32427e318", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Kết quả của xét nghiệm HbA1c sẽ được phân thành các mức độ như sau:", block_index: 8},
  {id: "ea0c02031ba61240adc475356d0d2281", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Bình thường: dưới 5,7%", block_index: 9},
  {id: "b800500f2a2a0fd0608e046b034d0ad6", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Tiền đái tháo đường (nguy cơ đái tháo đường): 5,7- 6,4%", block_index: 10},
  {id: "e9ca9e43b7c3a3d1d757b0ff71136f95", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Đái tháo đường: trên 6,5%", block_index: 11},
  {id: "dd1f19f1d466b1a76c2491dce34d2d17", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Đây là kết quả được đọc với người xét nghiệm HbA1c phục vụ cho chẩn đoán, đối với hầu hết người trưởng thành không mang thai, hoặc mắc tiểu đường type 2 thì mục tiêu hướng tới mức HbA1c là dưới 7%", block_index: 12},
  {id: "632d42bdad0f07cfb84a8ea83b2966c2", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "3. Kết quả của xét nghiệm HbA1c", text: "Một số bệnh lý có thể làm tăng nồng độ HbA1c nhưng kết quả lại vấn nằm trong phạm vi bình thường như: hội chứng Cushing, u tủy thượng thận, hội chứng buồng trứng đa nang", block_index: 13},
  {id: "7f0aea8ea0ad2172d848d5aa1ba5f3a9", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.1 HbA1c có thể tăng cao trong các trường hợp sau", text: "Tăng nồng độ glucose máu", block_index: 14},
  {id: "4cff90cc1cf9b64cff78089916df89bc", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.1 HbA1c có thể tăng cao trong các trường hợp sau", text: "Bệnh nhân đái tháo đường mới được chẩn đoán hoặc kiểm soát bệnh kém", block_index: 15},
  {id: "ed5bdcfec38d53785b1fe90b32958ec5", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.1 HbA1c có thể tăng cao trong các trường hợp sau", text: "Suy thận mạn , thiếu máu, thiếu sắt hoặc nghiện rượu", block_index: 16},
  {id: "c04ab708a93f1d49682209956f776b56", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.1 HbA1c có thể tăng cao trong các trường hợp sau", text: "Ngộ độc chì", block_index: 17},
  {id: "5a6d5a39aec2b00540963c8ab5b7580c", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Thiếu máu mãn tính", block_index: 18},
  {id: "c49acb9d0641fd4abacdb7566045f52b", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Thời gian sống của hồng cầu ngắn trong các bệnh lý như: thiếu máu tan máu, hồng cầu hình liềm, thalassemia", block_index: 19},
  {id: "a9964b8d526d87f6fd81868de6bb5c02", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Sau truyền máu, sau cắt lách hoặc sau khi dùng lượng lớn vitamin C và E", block_index: 20},
  {id: "359e4e1a511492254317c9e3974f4d5f", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Phụ nữ mang thai", block_index: 21},
  {id: "be39e2ab8da84c747a54b50ddfa178ec", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Bệnh nhân có thể an tâm vì đây là xét nghiệm không cần chuẩn bị gì đặc biệt, không phải ngừng ăn trước xét nghiệm và có thể thực hiện bất cứ lúc nào trong ngày thậm chí sau bữa ăn. Một số trường hợp có thể ngưng thuốc điều trị đái tháo đường trước khi làm xét nghiệm, thời gian làm xét nghiệm mất khoảng 1 giờ.", block_index: 22},
  {id: "9b0016a69b61e70cf0deb26e3c89b439", source_key: "hba1c", source_url: "https://www.vinmec.com/vie/bai-viet/xet-nghiem-hba1c-de-lam-gi-vi", title: "Xét nghiệm HbA1c để làm gì?", section: "4. Các trường hợp chỉ số HbA1c bất thường cần lưu ý > 4.2 HbA1c có thể giảm trong các trường hợp sau", text: "Xét nghiệm HbA1c là một trong những xét nghiệm được thực hiện trong Gói sàng lọc tim mạch và tiểu đường tại bệnh viện Đa khoa Quốc tế Vinmec. Để đăng ký thăm khám tại Bệnh viện Đa khoa Quốc tế Vinmec, Quý khách hàng có thể liên hệ Hệ thống Y tế Vinmec trên toàn quốc hoặc đăng ký trực tuyến TẠI ĐÂY .", block_index: 23}
] AS row
MERGE (n:SourceParagraph {id: row.id})
SET n.source_key = row.source_key, n.source_url = row.source_url, n.title = row.title, n.section = row.section, n.text = row.text, n.block_index = row.block_index
}

MATCH (a:Entity)-[r]->(b:Entity) RETURN a, r, b;
