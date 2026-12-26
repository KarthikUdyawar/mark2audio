Feature: Conversion survives a killed worker
  A worker killed during a conversion never breaks the audiobook already served.

  Scenario: Worker killed during a reconversion keeps the first audio
    Given a book "book.md" is converted and its audio is saved
    When the book is reconverted and the worker is killed at a random moment
    And the worker is started again
    Then the audio still downloads byte-identical to the saved copy
    And no partial audio file is left on disk
    And the latest job is "failed" with code "WORKER_RESTARTED"
