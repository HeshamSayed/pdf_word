import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { useAppSelector } from '../../hooks/useRedux';
import { toast } from 'react-toastify';
import api from '../../services/api';

interface BatchUploadProps {
  toolId: string;
  onSuccess: () => void;
}

interface FileWithProgress {
  file: File;
  status: 'pending' | 'uploading' | 'processing' | 'completed' | 'failed';
  progress: number;
  conversionId?: string;
  error?: string;
}

const BatchUpload: React.FC<BatchUploadProps> = ({ toolId, onSuccess }) => {
  const { user } = useAppSelector((state) => state.auth);
  const [files, setFiles] = useState<FileWithProgress[]>([]);
  const [uploading, setUploading] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (!user?.is_pro) {
      toast.error('Batch processing is only available for PRO users');
      return;
    }

    if (acceptedFiles.length > 20) {
      toast.error('Maximum 20 files allowed in batch');
      return;
    }

    const filesWithProgress = acceptedFiles.map((file) => ({
      file,
      status: 'pending' as const,
      progress: 0,
    }));

    setFiles(filesWithProgress);
  }, [user]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/*': ['.jpg', '.jpeg', '.png'],
      'application/msword': ['.doc', '.docx'],
      'application/vnd.ms-excel': ['.xls', '.xlsx'],
      'application/vnd.ms-powerpoint': ['.ppt', '.pptx'],
    },
    multiple: true,
    maxFiles: 20,
  });

  const handleBatchUpload = async () => {
    if (files.length === 0) return;

    setUploading(true);

    try {
      const formData = new FormData();
      files.forEach((fileObj) => {
        formData.append('files', fileObj.file);
      });
      formData.append('tool', toolId);

      const response = await api.batchUpload(formData);
      const { conversion_ids } = response.data;

      // Update files with conversion IDs
      const updatedFiles = files.map((fileObj, index) => ({
        ...fileObj,
        conversionId: conversion_ids[index],
        status: 'processing' as const,
        progress: 50,
      }));

      setFiles(updatedFiles);

      // Poll for completion
      pollBatchStatus(conversion_ids);
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'Batch upload failed');
      setUploading(false);
    }
  };

  const pollBatchStatus = async (conversionIds: string[]) => {
    const checkStatus = async () => {
      const statuses = await Promise.all(
        conversionIds.map((id) => api.getConversionStatus(id))
      );

      const updatedFiles = files.map((fileObj, index) => {
        const status = statuses[index].data;

        if (status.status === 'COMPLETED') {
          return {
            ...fileObj,
            status: 'completed' as const,
            progress: 100,
          };
        } else if (status.status === 'FAILED') {
          return {
            ...fileObj,
            status: 'failed' as const,
            progress: 0,
            error: status.error_message,
          };
        } else {
          return {
            ...fileObj,
            status: 'processing' as const,
            progress: 75,
          };
        }
      });

      setFiles(updatedFiles);

      // Check if all are done
      const allDone = updatedFiles.every(
        (f) => f.status === 'completed' || f.status === 'failed'
      );

      if (allDone) {
        setUploading(false);
        const successCount = updatedFiles.filter((f) => f.status === 'completed').length;
        toast.success(`Batch complete: ${successCount}/${updatedFiles.length} files converted`);
        onSuccess();
      } else {
        setTimeout(checkStatus, 2000);
      }
    };

    checkStatus();
  };

  const handleDownloadAll = async () => {
    const completedFiles = files.filter((f) => f.status === 'completed');

    for (const fileObj of completedFiles) {
      if (fileObj.conversionId) {
        try {
          const response = await api.downloadFile(fileObj.conversionId);
          const url = window.URL.createObjectURL(new Blob([response.data]));
          const link = document.createElement('a');
          link.href = url;
          link.setAttribute('download', `converted_${fileObj.file.name}`);
          document.body.appendChild(link);
          link.click();
          link.remove();
        } catch (error) {
          console.error('Download failed for', fileObj.file.name);
        }
      }
    }
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  return (
    <div className="space-y-6">
      {/* Dropzone */}
      {files.length === 0 && (
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
            isDragActive ? 'border-primary-600 bg-primary-50' : 'border-gray-300 hover:border-primary-400'
          }`}
        >
          <input {...getInputProps()} />
          <div className="text-5xl mb-4">📦</div>
          <p className="text-lg font-semibold mb-2">
            {isDragActive ? 'Drop files here' : 'Batch Processing - Upload Multiple Files'}
          </p>
          <p className="text-gray-600">
            Click or drag up to 20 files (PRO feature)
          </p>
        </div>
      )}

      {/* File List */}
      {files.length > 0 && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="font-semibold text-lg">{files.length} Files Selected</h3>
            {!uploading && (
              <button onClick={() => setFiles([])} className="text-red-600 hover:underline">
                Clear All
              </button>
            )}
          </div>

          {files.map((fileObj, index) => (
            <div key={index} className="card">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3 flex-1">
                  {/* Status Icon */}
                  <div className="text-2xl">
                    {fileObj.status === 'pending' && '⏱️'}
                    {fileObj.status === 'uploading' && '⬆️'}
                    {fileObj.status === 'processing' && '⚙️'}
                    {fileObj.status === 'completed' && '✅'}
                    {fileObj.status === 'failed' && '❌'}
                  </div>

                  {/* File Info */}
                  <div className="flex-1">
                    <p className="font-medium">{fileObj.file.name}</p>
                    <p className="text-sm text-gray-600">
                      {(fileObj.file.size / 1024 / 1024).toFixed(2)} MB
                    </p>

                    {/* Progress Bar */}
                    {(fileObj.status === 'uploading' || fileObj.status === 'processing') && (
                      <div className="mt-2">
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${fileObj.progress}%` }}
                          />
                        </div>
                      </div>
                    )}

                    {fileObj.error && (
                      <p className="text-sm text-red-600 mt-1">{fileObj.error}</p>
                    )}
                  </div>

                  {/* Status Badge */}
                  <div>
                    <span
                      className={`px-3 py-1 rounded-full text-sm font-semibold ${
                        fileObj.status === 'completed'
                          ? 'bg-green-100 text-green-800'
                          : fileObj.status === 'failed'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}
                    >
                      {fileObj.status.charAt(0).toUpperCase() + fileObj.status.slice(1)}
                    </span>
                  </div>
                </div>

                {/* Actions */}
                {fileObj.status === 'pending' && !uploading && (
                  <button
                    onClick={() => removeFile(index)}
                    className="ml-4 text-red-600 hover:text-red-700"
                  >
                    Remove
                  </button>
                )}
              </div>
            </div>
          ))}

          {/* Action Buttons */}
          <div className="flex gap-4">
            {!uploading && files.every((f) => f.status === 'pending') && (
              <button onClick={handleBatchUpload} className="btn-primary flex-1">
                Start Batch Conversion
              </button>
            )}

            {files.some((f) => f.status === 'completed') && (
              <button onClick={handleDownloadAll} className="btn-primary flex-1">
                Download All Completed ({files.filter((f) => f.status === 'completed').length})
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default BatchUpload;
