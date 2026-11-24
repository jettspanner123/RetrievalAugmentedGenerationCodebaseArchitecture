from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class BatchUploadSummaryDTO(ApplicationBaseDTO):
    """
    Final streamed event for a batch upload, summarizing all file outcomes.
    """

    TotalFiles: int
    SucceededCount: int
    DuplicateCount: int
    FailedCount: int
