class Analyzer {
    async analyze(content, fileName, fileType, ratio) {
        return { success: false, error: { code: 'NOT_IMPLEMENTED', message: 'Analyzer not implemented' } };
    }
}

export default Analyzer;
