import Foundation

/// 待办数据存储：内存中的数组 + UserDefaults 本地持久化。
final class TodoStore: ObservableObject {
    @Published var items: [TodoItem] = [] {
        didSet { save() }
    }

    private let storageKey = "daytodo.items.v1"

    init() {
        load()
    }

    /// 尚未完成的数量。
    var openCount: Int {
        items.filter { !$0.isDone }.count
    }

    /// 是否还有已完成的事项（用于控制"清除已完成"按钮）。
    var hasDoneItems: Bool {
        items.contains { $0.isDone }
    }

    /// 新建一条待办，空标题会被忽略。
    func add(title: String) {
        let trimmed = title.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }
        items.insert(TodoItem(title: trimmed), at: 0)
    }

    /// 切换完成状态。
    func toggle(_ item: TodoItem) {
        guard let index = items.firstIndex(where: { $0.id == item.id }) else { return }
        items[index].isDone.toggle()
    }

    /// 列表左滑删除。
    func delete(at offsets: IndexSet) {
        items.remove(atOffsets: offsets)
    }

    /// 删除全部已完成事项。
    func clearDone() {
        items.removeAll { $0.isDone }
    }

    private func load() {
        guard let data = UserDefaults.standard.data(forKey: storageKey) else { return }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        guard let decoded = try? decoder.decode([TodoItem].self, from: data) else { return }
        items = decoded
    }

    private func save() {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        guard let data = try? encoder.encode(items) else { return }
        UserDefaults.standard.set(data, forKey: storageKey)
    }
}
