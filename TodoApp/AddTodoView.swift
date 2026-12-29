import SwiftUI

/// 新建待办的弹窗。
struct AddTodoView: View {
    @Environment(\.dismiss) private var dismiss
    @State private var title = ""

    /// 保存回调，传回去掉首尾空白后的标题。
    let onSave: (String) -> Void

    private var trimmedTitle: String {
        title.trimmingCharacters(in: .whitespacesAndNewlines)
    }

    var body: some View {
        NavigationStack {
            Form {
                Section("待办内容") {
                    TextField("例如：把简历发给 HR", text: $title)
                        .onSubmit(save)
                }
            }
            .navigationTitle("新建待办")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("取消") {
                        dismiss()
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("保存", action: save)
                        .disabled(trimmedTitle.isEmpty)
                }
            }
        }
    }

    private func save() {
        guard !trimmedTitle.isEmpty else { return }
        onSave(trimmedTitle)
        dismiss()
    }
}

#Preview {
    AddTodoView { _ in }
}
