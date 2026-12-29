import SwiftUI

/// 待办清单主界面。
struct TodoListView: View {
    @StateObject private var store = TodoStore()
    @State private var showingAdd = false

    var body: some View {
        NavigationStack {
            List {
                if store.items.isEmpty {
                    emptyState
                } else {
                    ForEach(store.items) { item in
                        TodoRow(item: item) {
                            store.toggle(item)
                        }
                    }
                    .onDelete { offsets in
                        store.delete(at: offsets)
                    }
                }
            }
            .listStyle(.insetGrouped)
            .navigationTitle("今日待办")
            .toolbar {
                if store.hasDoneItems {
                    ToolbarItem(placement: .navigationBarLeading) {
                        Button("清除已完成") {
                            store.clearDone()
                        }
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button {
                        showingAdd = true
                    } label: {
                        Image(systemName: "plus.circle.fill")
                    }
                    .accessibilityLabel("添加待办")
                }
            }
            .sheet(isPresented: $showingAdd) {
                AddTodoView { title in
                    store.add(title: title)
                }
            }
            .safeAreaInset(edge: .bottom) {
                footer
            }
        }
    }

    private var emptyState: some View {
        VStack(spacing: 10) {
            Image(systemName: "checkmark.circle")
                .font(.system(size: 44))
                .foregroundStyle(.secondary)
            Text("还没有待办事项")
                .font(.headline)
            Text("点右上角 + 添加第一条")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 40)
        .listRowBackground(Color.clear)
    }

    private var footer: some View {
        HStack {
            Text("共 \(store.items.count) 条 · 未完成 \(store.openCount) 条")
                .font(.footnote)
                .foregroundStyle(.secondary)
            Spacer()
        }
        .padding(.horizontal, 20)
        .padding(.vertical, 10)
        .background(.bar)
    }
}

/// 单行待办。
struct TodoRow: View {
    let item: TodoItem
    let onToggle: () -> Void

    var body: some View {
        Button(action: onToggle) {
            HStack(spacing: 12) {
                Image(systemName: item.isDone ? "checkmark.circle.fill" : "circle")
                    .font(.title3)
                    .foregroundStyle(item.isDone ? Color.accentColor : Color.secondary)
                Text(item.title)
                    .strikethrough(item.isDone, color: .secondary)
                    .foregroundStyle(item.isDone ? Color.secondary : Color.primary)
                Spacer()
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

#Preview {
    TodoListView()
}
