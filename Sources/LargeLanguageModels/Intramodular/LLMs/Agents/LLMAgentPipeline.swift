//
// Copyright (c) Vatsal Manot
//

import Foundation
import Swallow

// MARK: - Stage protocol

/// A single stage in an LLM-driven agent pipeline.
///
/// Each stage receives a plain-text input, processes it with an LLM using
/// its ``systemPrompt``, and returns a plain-text output that feeds the next stage.
public protocol LLMAgentStage: Sendable {
    /// A human-readable label for this stage (e.g. `"Observer"`).
    var stageName: String { get }

    /// The system prompt that instructs the LLM on how to behave in this stage.
    var systemPrompt: String { get }

    /// Process `input` using `llm` and return the stage's output.
    func process(input: String, using llm: any LLMRequestHandling) async throws -> String
}

extension LLMAgentStage {
    public func process(input: String, using llm: any LLMRequestHandling) async throws -> String {
        let messages: [AbstractLLM.ChatMessage] = [
            .system(systemPrompt),
            .user(input),
        ]
        let completion = try await llm.complete(messages)
        return try completion.toString()
    }
}

// MARK: - Built-in stages

extension AbstractLLM {
    /// Observes raw input (events, signals, changes) and describes what is happening.
    public struct ObserverStage: LLMAgentStage {
        public let stageName: String = "Observer"
        public let systemPrompt: String

        public init(
            systemPrompt: String = """
            You are an observer agent. Given raw input data, events, or signals, \
            clearly describe what is happening. Be concise and factual.
            """
        ) {
            self.systemPrompt = systemPrompt
        }
    }

    /// Analyses observations to discover meaning, patterns, and predictions.
    public struct ResearchStage: LLMAgentStage {
        public let stageName: String = "Research"
        public let systemPrompt: String

        public init(
            systemPrompt: String = """
            You are a research agent. Given an observation, analyse its meaning, \
            identify patterns, and make predictions. Provide a concise analytical summary.
            """
        ) {
            self.systemPrompt = systemPrompt
        }
    }

    /// Takes research results and produces a concrete decision or action recommendation.
    public struct DecisionStage: LLMAgentStage {
        public let stageName: String = "Decision"
        public let systemPrompt: String

        public init(
            systemPrompt: String = """
            You are a decision agent. Given research findings, produce a clear, \
            actionable decision or recommendation. Be direct and specific.
            """
        ) {
            self.systemPrompt = systemPrompt
        }
    }
}

// MARK: - Pipeline result

extension AbstractLLM {
    /// The output produced by each stage of an ``AgentPipeline`` run.
    public struct AgentPipelineResult: Sendable {
        /// Raw input passed into the pipeline.
        public let input: String
        /// Output from the ``ObserverStage``: what is happening.
        public let observation: String
        /// Output from the ``ResearchStage``: what it means.
        public let research: String
        /// Output from the ``DecisionStage``: what to do.
        public let decision: String
    }
}

// MARK: - Pipeline

extension AbstractLLM {
    /// A sequential Observer → Research → Decision agent pipeline.
    ///
    /// Each stage's output becomes the next stage's input, mirroring the
    /// Reality → Observation → Intelligence → Decision flow.
    ///
    /// ```swift
    /// let pipeline = AbstractLLM.AgentPipeline(llm: myLLM)
    /// let result = try await pipeline.run(input: "Server CPU spiked to 98% at 03:00 UTC")
    /// print(result.decision) // "Scale out the web tier by two instances …"
    /// ```
    public struct AgentPipeline: Sendable {
        public let observer: any LLMAgentStage
        public let researcher: any LLMAgentStage
        public let decisionMaker: any LLMAgentStage
        public let llm: any LLMRequestHandling

        public init(
            observer: any LLMAgentStage = ObserverStage(),
            researcher: any LLMAgentStage = ResearchStage(),
            decisionMaker: any LLMAgentStage = DecisionStage(),
            llm: any LLMRequestHandling
        ) {
            self.observer = observer
            self.researcher = researcher
            self.decisionMaker = decisionMaker
            self.llm = llm
        }

        /// Run the full Observer → Research → Decision pipeline on `input`.
        ///
        /// - Parameter input: The raw reality input (events, signals, data).
        /// - Returns: An ``AgentPipelineResult`` containing each stage's output.
        public func run(input: String) async throws -> AgentPipelineResult {
            let observation = try await observer.process(input: input, using: llm)
            let research = try await researcher.process(input: observation, using: llm)
            let decision = try await decisionMaker.process(input: research, using: llm)
            return AgentPipelineResult(
                input: input,
                observation: observation,
                research: research,
                decision: decision
            )
        }
    }
}

// MARK: - Automation environment & simulation

extension AbstractLLM {
    /// A high-level goal for an agent run.
    public struct AgentGoal: Sendable, Hashable {
        public let name: String
        public let objective: String
        public let successCriteria: String

        public init(name: String, objective: String, successCriteria: String) {
            self.name = name
            self.objective = objective
            self.successCriteria = successCriteria
        }
    }

    /// A concrete task that contributes toward a goal.
    public struct AgentTask: Sendable, Hashable {
        public let id: String
        public let name: String
        public let description: String
        public let expectedOutcome: String

        public init(
            id: String? = nil,
            name: String,
            description: String,
            expectedOutcome: String
        ) {
            self.id = id ?? UUID().uuidString
            self.name = name
            self.description = description
            self.expectedOutcome = expectedOutcome
        }
    }

    /// Shared context that describes execution constraints and integrations.
    public struct AgentRunContext: Sendable, Hashable {
        public let environmentSummary: String
        public let integrations: [String]
        public let constraints: [String]

        public init(
            environmentSummary: String,
            integrations: [String] = [],
            constraints: [String] = []
        ) {
            self.environmentSummary = environmentSummary
            self.integrations = integrations
            self.constraints = constraints
        }
    }

    /// A structured output of a goal/task run through the pipeline.
    public struct AgentExecutionBlueprint: Sendable, Hashable {
        public let goal: AgentGoal
        public let tasks: [AgentTask]
        public let context: AgentRunContext
        public let observation: String
        public let research: String
        public let decision: String
        public let orderedActions: [String]
    }

    /// A simulation scenario to validate the planned execution path.
    public struct AgentSimulationScenario: Sendable, Hashable {
        public let name: String
        public let input: String
        public let assumptions: [String]

        public init(
            name: String,
            input: String,
            assumptions: [String] = []
        ) {
            self.name = name
            self.input = input
            self.assumptions = assumptions
        }
    }

    /// Result of simulating a specific scenario.
    public struct AgentSimulationResult: Sendable, Hashable {
        public let scenario: AgentSimulationScenario
        public let blueprint: AgentExecutionBlueprint
    }

    /// A configurable execution environment for task/goal automation.
    public struct AgentAutomationEnvironment: Sendable {
        public let pipeline: AgentPipeline

        public init(pipeline: AgentPipeline) {
            self.pipeline = pipeline
        }

        public init(
            observer: any LLMAgentStage = ObserverStage(),
            researcher: any LLMAgentStage = ResearchStage(),
            decisionMaker: any LLMAgentStage = DecisionStage(),
            llm: any LLMRequestHandling
        ) {
            self.pipeline = AgentPipeline(
                observer: observer,
                researcher: researcher,
                decisionMaker: decisionMaker,
                llm: llm
            )
        }

        /// Execute a goal with tasks and context, returning a structured blueprint.
        public func execute(
            goal: AgentGoal,
            tasks: [AgentTask],
            context: AgentRunContext
        ) async throws -> AgentExecutionBlueprint {
            let input = Self.composeInput(
                goal: goal,
                tasks: tasks,
                context: context
            )

            let result = try await pipeline.run(input: input)

            return AgentExecutionBlueprint(
                goal: goal,
                tasks: tasks,
                context: context,
                observation: result.observation,
                research: result.research,
                decision: result.decision,
                orderedActions: Self.extractOrderedActions(from: result.decision)
            )
        }

        /// Simulate multiple scenarios against the same goal and task blueprint.
        public func simulate(
            goal: AgentGoal,
            tasks: [AgentTask],
            context: AgentRunContext,
            scenarios: [AgentSimulationScenario]
        ) async throws -> [AgentSimulationResult] {
            let indexedResults = try await withThrowingTaskGroup(
                of: (Int, AgentSimulationResult).self,
                returning: [(Int, AgentSimulationResult)].self
            ) { group in
                for (index, scenario) in scenarios.enumerated() {
                    group.addTask {
                        let scenarioContext = AgentRunContext(
                            environmentSummary: "\(context.environmentSummary)\nScenario: \(scenario.name)\nScenario Input: \(scenario.input)",
                            integrations: context.integrations,
                            constraints: context.constraints + scenario.assumptions
                        )

                        let blueprint = try await execute(
                            goal: goal,
                            tasks: tasks,
                            context: scenarioContext
                        )

                        return (
                            index,
                            AgentSimulationResult(
                                scenario: scenario,
                                blueprint: blueprint
                            )
                        )
                    }
                }

                var results: [(Int, AgentSimulationResult)] = []
                results.reserveCapacity(scenarios.count)

                for try await item in group {
                    results.append(item)
                }

                return results
            }

            return indexedResults
                .sorted(by: { $0.0 < $1.0 })
                .map(\.1)
        }
    }
}

extension AbstractLLM.AgentAutomationEnvironment {
    private static func composeInput(
        goal: AbstractLLM.AgentGoal,
        tasks: [AbstractLLM.AgentTask],
        context: AbstractLLM.AgentRunContext
    ) -> String {
        let taskLines = tasks.map { task in
            "- [\(task.id)] \(task.name): \(task.description) | expected outcome: \(task.expectedOutcome)"
        }.joined(separator: "\n")

        let integrations = context.integrations.isEmpty
            ? "none"
            : context.integrations.joined(separator: ", ")
        let constraints = context.constraints.isEmpty
            ? "none"
            : context.constraints.joined(separator: ", ")

        return """
        Goal name: \(goal.name)
        Objective: \(goal.objective)
        Success criteria: \(goal.successCriteria)

        Environment:
        \(context.environmentSummary)

        Integrations: \(integrations)
        Constraints: \(constraints)

        Tasks:
        \(taskLines)
        """
    }

    private static func extractOrderedActions(from decision: String) -> [String] {
        let lines = decision.split(separator: "\n").map { String($0).trimmingCharacters(in: .whitespacesAndNewlines) }
        let actions = lines
            .compactMap { line -> String? in
                guard !line.isEmpty else {
                    return nil
                }

                let bulletStripped = line.trimmingCharacters(in: CharacterSet(charactersIn: "-•* \t"))
                let numberPattern = #"^\d+[\.\)]\s*"#
                let hasBulletPrefix = line.first.map { "-•*".contains($0) } ?? false
                let numberRange = bulletStripped.range(of: numberPattern, options: .regularExpression)
                let normalized: String = {
                    guard let range = numberRange else {
                        return bulletStripped
                    }
                    return String(bulletStripped[range.upperBound...]).trimmingCharacters(in: .whitespacesAndNewlines)
                }()

                guard !normalized.isEmpty else {
                    return nil
                }

                return (hasBulletPrefix || numberRange != nil) ? normalized : nil
            }

        return actions
    }
}
