# Caro_AI_Search_Project

## Chạy nhanh

- Mở menu tương tác mặc định:
  - `python3 Caro_AI_Search_Project/src/main.py`
- Chạy GUI:
  - `python3 Caro_AI_Search_Project/src/main.py gui`
- Chơi console người vs AI:
  - `python3 Caro_AI_Search_Project/src/main.py console --depth 2 --size 15`

## Headless evaluation mới

- AI vs Random, mặc định 10 trận với 5 trận AI đi trước và 5 trận AI đi sau:
  - `python3 Caro_AI_Search_Project/src/main.py eval-random --depth 2 --matches 10 --size 15`
- Level-vs-Level, mặc định 10 trận và đổi lượt đi trước/sau cân bằng:
  - `python3 Caro_AI_Search_Project/src/main.py eval-levels --depth1 1 --depth2 2 --matches 10 --size 15`

Output evaluation sẽ log rõ từng ván theo `Thắng` / `Thua` / `Hòa`, đồng thời tổng hợp các metrics trung bình theo lượt cho từng bên như:

- `elapsed_ms`
- `nodes_visited`
- `candidate_moves`
- `search_depth`

Backend headless vẫn giữ engine tách khỏi UI. Các agent và solver hiện expose stats qua thuộc tính:

- `AlphaBetaSolver.last_search_stats`
- `RandomAgent.last_move_stats`
- `AIAgent.last_move_stats`
