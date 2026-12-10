import UIKit

// 首页（本机 CarPlay）的车型卡片和常用功能格子。
// 这里只负责显示；状态和动作都由 ReceiverViewController 提供（见该文件末尾的 HomeDashboard 扩展），
// 这样同步上游时，大文件里只多出几行接线代码。

/// 车型卡片要显示的内容。
struct HomeDashboardState {
    struct Step {
        let text: String
        /// nil 表示需要手动完成的步骤，只显示序号；true / false 表示 App 能自动判断的步骤。
        let done: Bool?
    }
    var vehicle: String
    var canChangeVehicle: Bool
    var wifiText: String
    var wifiReady: Bool
    var identityReady: Bool
    var steps: [Step]
}

/// 不可点的状态标签，例如「CFMOTO-xxxx · 192.168.49.2」。
final class HomePill: UIButton {
    override init(frame: CGRect) {
        super.init(frame: frame)
        var configuration = UIButton.Configuration.filled()
        configuration.cornerStyle = .capsule
        configuration.buttonSize = .small
        configuration.imagePadding = 5
        configuration.titleLineBreakMode = .byTruncatingMiddle
        self.configuration = configuration
        isUserInteractionEnabled = false
        contentHorizontalAlignment = .leading
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }

    func set(_ text: String, symbol: String, ready: Bool) {
        let color: UIColor = ready ? .systemGreen : .systemOrange
        configuration?.title = text
        configuration?.image = UIImage(systemName: symbol)
        configuration?.baseForegroundColor = color
        configuration?.baseBackgroundColor = color.withAlphaComponent(0.15)
        accessibilityLabel = text
    }
}

/// 首页顶部：当前车型（点按切换）、Wi-Fi 与 MFi 状态、连接步骤。
final class HomeVehicleCard: UIView {
    /// 显示车型名称的按钮；菜单由 ReceiverViewController 设置。
    let picker = UIButton(type: .system)
    private let chevron = UIImageView(image: UIImage(systemName: "chevron.up.chevron.down"))
    private let wifiPill = HomePill()
    private let identityPill = HomePill()
    private let stepsTitle = UILabel()
    private let stepsStack = UIStackView()

    override init(frame: CGRect) {
        super.init(frame: frame)
        backgroundColor = UIColor.systemBlue.withAlphaComponent(0.1)
        layer.cornerRadius = 18
        layer.cornerCurve = .continuous

        var configuration = UIButton.Configuration.plain()
        configuration.image = UIImage(systemName: "scooter",
                                      withConfiguration: UIImage.SymbolConfiguration(pointSize: 26, weight: .semibold))
        configuration.imagePadding = 12
        configuration.contentInsets = .zero
        configuration.titleAlignment = .leading
        configuration.titleTextAttributesTransformer = UIConfigurationTextAttributesTransformer { attributes in
            var attributes = attributes
            attributes.font = UIFont.systemFont(ofSize: 22, weight: .bold)
            attributes.foregroundColor = UIColor.label
            return attributes
        }
        configuration.subtitleTextAttributesTransformer = UIConfigurationTextAttributesTransformer { attributes in
            var attributes = attributes
            attributes.font = UIFont.preferredFont(forTextStyle: .footnote)
            attributes.foregroundColor = UIColor.secondaryLabel
            return attributes
        }
        picker.configuration = configuration
        picker.contentHorizontalAlignment = .leading
        picker.showsMenuAsPrimaryAction = true
        picker.tintColor = .systemBlue
        picker.titleLabel?.numberOfLines = 2

        chevron.tintColor = .secondaryLabel
        chevron.contentMode = .scaleAspectFit
        chevron.setContentHuggingPriority(.required, for: .horizontal)
        chevron.isAccessibilityElement = false
        let header = UIStackView(arrangedSubviews: [picker, chevron])
        header.alignment = .center
        header.spacing = 8

        let pills = UIStackView(arrangedSubviews: [wifiPill, identityPill])
        pills.axis = .vertical
        pills.alignment = .leading
        pills.spacing = 6

        stepsTitle.text = CWL("连接步骤")
        stepsTitle.font = .preferredFont(forTextStyle: .subheadline)
        stepsTitle.adjustsFontForContentSizeCategory = true
        stepsTitle.textColor = .secondaryLabel
        stepsStack.axis = .vertical
        stepsStack.spacing = 6

        let stack = UIStackView(arrangedSubviews: [header, pills, stepsTitle, stepsStack])
        stack.axis = .vertical
        stack.spacing = 12
        stack.setCustomSpacing(6, after: stepsTitle)
        stack.translatesAutoresizingMaskIntoConstraints = false
        addSubview(stack)
        NSLayoutConstraint.activate([
            stack.topAnchor.constraint(equalTo: topAnchor, constant: 16),
            stack.bottomAnchor.constraint(equalTo: bottomAnchor, constant: -16),
            stack.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 16),
            stack.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -16)
        ])
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }

    func update(_ state: HomeDashboardState) {
        picker.configuration?.title = state.vehicle
        picker.configuration?.subtitle = state.canChangeVehicle ? CWL("点按切换车型") : CWL("停止 CarPlay 后才能切换车型")
        picker.isEnabled = state.canChangeVehicle
        chevron.isHidden = !state.canChangeVehicle
        picker.accessibilityLabel = CWL("当前车型：{1}", [state.vehicle])

        wifiPill.set(state.wifiText, symbol: state.wifiReady ? "wifi" : "wifi.exclamationmark", ready: state.wifiReady)
        identityPill.set(state.identityReady ? CWL("MFi 身份正常") : CWL("缺少 MFi 身份，无法启动"),
                         symbol: state.identityReady ? "checkmark.shield.fill" : "exclamationmark.shield.fill",
                         ready: state.identityReady)

        stepsStack.arrangedSubviews.forEach { $0.removeFromSuperview() }
        stepsTitle.isHidden = state.steps.isEmpty
        stepsStack.isHidden = state.steps.isEmpty
        for (index, step) in state.steps.enumerated() {
            stepsStack.addArrangedSubview(Self.stepRow(step, number: index + 1))
        }
    }

    private static func stepRow(_ step: HomeDashboardState.Step, number: Int) -> UIView {
        let symbol: String
        let color: UIColor
        switch step.done {
        case .some(true): symbol = "checkmark.circle.fill"; color = .systemGreen
        case .some(false): symbol = "circle"; color = .tertiaryLabel
        case .none: symbol = number <= 50 ? "\(number).circle" : "circle"; color = .secondaryLabel
        }
        let icon = UIImageView(image: UIImage(systemName: symbol))
        icon.tintColor = color
        icon.contentMode = .scaleAspectFit
        icon.setContentHuggingPriority(.required, for: .horizontal)
        icon.widthAnchor.constraint(equalToConstant: 20).isActive = true
        let label = UILabel()
        label.text = step.text
        label.font = .preferredFont(forTextStyle: .subheadline)
        label.adjustsFontForContentSizeCategory = true
        label.numberOfLines = 0
        label.textColor = step.done == true ? .secondaryLabel : .label
        let row = UIStackView(arrangedSubviews: [icon, label])
        row.spacing = 8
        row.alignment = .center
        row.isAccessibilityElement = true
        row.accessibilityLabel = step.done == true ? CWL("已完成：{1}", [step.text]) : step.text
        return row
    }
}

/// 首页的一个常用功能按钮。
struct HomeTile {
    let title: String
    let symbol: String
    let color: UIColor
    let action: () -> Void
}

/// 常用功能格子，每行 3 个。
final class HomeQuickActions: UIStackView {
    private static let columns = 3

    override init(frame: CGRect) {
        super.init(frame: frame)
        axis = .vertical
        spacing = 10
    }
    required init(coder: NSCoder) { fatalError("init(coder:) is not supported") }

    func setTiles(_ tiles: [HomeTile]) {
        arrangedSubviews.forEach { $0.removeFromSuperview() }
        let title = UILabel()
        title.text = CWL("常用功能")
        title.font = .preferredFont(forTextStyle: .subheadline)
        title.adjustsFontForContentSizeCategory = true
        title.textColor = .secondaryLabel
        addArrangedSubview(title)
        var index = 0
        while index < tiles.count {
            let row = UIStackView()
            row.axis = .horizontal
            row.distribution = .fillEqually
            row.alignment = .fill
            row.spacing = 10
            for column in 0..<Self.columns {
                if index + column < tiles.count {
                    row.addArrangedSubview(Self.button(for: tiles[index + column]))
                } else {
                    row.addArrangedSubview(UIView())
                }
            }
            addArrangedSubview(row)
            index += Self.columns
        }
    }

    private static func button(for tile: HomeTile) -> UIButton {
        var configuration = UIButton.Configuration.gray()
        configuration.image = UIImage(systemName: tile.symbol,
                                      withConfiguration: UIImage.SymbolConfiguration(pointSize: 20, weight: .semibold))
        configuration.imagePlacement = .top
        configuration.imagePadding = 6
        configuration.title = tile.title
        configuration.titleLineBreakMode = .byTruncatingTail
        configuration.titleTextAttributesTransformer = UIConfigurationTextAttributesTransformer { attributes in
            var attributes = attributes
            attributes.font = UIFont.preferredFont(forTextStyle: .footnote)
            return attributes
        }
        configuration.baseForegroundColor = .label
        let color = tile.color
        configuration.imageColorTransformer = UIConfigurationColorTransformer { _ in color }
        configuration.cornerStyle = .large
        configuration.contentInsets = NSDirectionalEdgeInsets(top: 12, leading: 4, bottom: 12, trailing: 4)
        let action = tile.action
        let button = UIButton(configuration: configuration, primaryAction: UIAction { _ in action() })
        button.accessibilityLabel = tile.title
        return button
    }
}
